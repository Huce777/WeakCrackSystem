import paramiko
from paramiko.ssh_exception import (
    SSHException, AuthenticationException, NoValidConnectionsError
)
from .scanner import Scanner


class SSHScanner(Scanner):
    def __init__(self, target, port=22, wordlist=None, result_db=None, username_list=None):
        super().__init__(target, port, wordlist, result_db, username_list)

    def scan(self):
        """Perform SSH brute force scan"""
        self.running = True
        self.results = []

        for username in self.username_list:
            if not self.running:
                break

            for password in self.wordlist:
                if not self.running:
                    break

                success = False
                try:
                    # Create SSH client
                    ssh = paramiko.SSHClient()
                    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

                    # Attempt connection
                    ssh.connect(
                        self.target,
                        port=self.port,
                        username=username,
                        password=password,
                        timeout=5,
                        banner_timeout=5
                    )
                    success = True
                    ssh.close()

                except AuthenticationException:
                    pass  # Authentication failed
                except (NoValidConnectionsError, SSHException, TimeoutError):
                    # Connection failed for other reasons
                    self.running = False
                    break
                finally:
                    # Save result
                    self._save_result(username, password, success)

                    # Stop early if we found a valid credential
                    if success:
                        break

        self.running = False
        return self.results
