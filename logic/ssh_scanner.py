import socket
import logging
import paramiko
from paramiko.ssh_exception import AuthenticationException, NoValidConnectionsError, SSHException
from .scanner import Scanner

logger = logging.getLogger(__name__)


class SSHScanner(Scanner):
    def __init__(self, target, port=22, wordlist=None, result_db=None, username_list=None,
                 timeout=5, banner_timeout=5, probe_timeout=2):
        super().__init__(target, port, wordlist, result_db, username_list)
        # 单次连接超时
        self.timeout = timeout
        self.banner_timeout = banner_timeout
        # 用于开始前的端口可达性探测（较短）
        self.probe_timeout = probe_timeout

    def _port_probe(self):
        """快速探测目标端口是否可以建立 TCP 连接；失败则返回 False"""
        try:
            with socket.create_connection((self.target, int(self.port)), timeout=self.probe_timeout):
                return True
        except Exception as e:
            logger.debug(f"Port probe failed for {self.target}:{self.port}: {e}")
            return False

    def scan(self):
        """Perform SSH brute force scan (更稳健的错误处理)"""
        self.running = True
        self.results = []

        # 快速探测端口可达性，节省在不可达时做大量重试的时间
        if not self._port_probe():
            logger.warning(f"Target {self.target}:{self.port} seems unreachable (port probe failed).")
            # 可选择保存一条不可达的结果或直接返回
            self.running = False
            return self.results

        for username in self.username_list:
            if not self.running:
                break

            for password in self.wordlist:
                if not self.running:
                    break

                success = False
                try:
                    ssh = paramiko.SSHClient()
                    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

                    # Attempt connection
                    ssh.connect(
                        self.target,
                        port=int(self.port),
                        username=username,
                        password=password,
                        timeout=self.timeout,
                        banner_timeout=self.banner_timeout,
                        look_for_keys=False,
                        allow_agent=False
                    )
                    success = True
                    ssh.close()

                except AuthenticationException:
                    # 认证失败，继续尝试下一个密码
                    logger.debug(f"SSH auth failed for {username}:{password} on {self.target}:{self.port}")
                except (NoValidConnectionsError, SSHException, socket.timeout, OSError) as e:
                    # 连接层错误：记录并跳过此 credential，但不直接把 running 设为 False
                    logger.warning(f"SSH connection error to {self.target}:{self.port} with {username}/{password}: {e}")
                    # 小提示：如果出现连续多次此类错误，可以考虑计数并在达到阈值后中止扫描
                    # 例如：连续 5 次连接失败 -> 认为目标暂不可达并退出扫描器
                    # 这里选择继续尝试其余 credentials
                    continue
                finally:
                    # Save result (会把所有尝试都记录到结果数据库)
                    try:
                        self._save_result(username, password, success)
                    except Exception as e:
                        logger.error(f"Failed to save result: {e}")

                    if success:
                        # 找到有效凭证后可提前结束当前用户名的尝试（或整个扫描器）
                        self.running = False
                        break

        self.running = False
        return self.results
