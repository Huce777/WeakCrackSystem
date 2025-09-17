import requests
from requests.exceptions import RequestException
from .scanner import Scanner


class HTTPScanner(Scanner):
    def __init__(self, target, port=80, wordlist=None, result_db=None,
                 username_list=None, login_path="/login", method="post"):
        super().__init__(target, port, wordlist, result_db, username_list)
        self.login_path = login_path
        self.method = method.lower()
        self.base_url = f"http://{target}:{port}"
        if port == 443:
            self.base_url = f"https://{target}:{port}"
        self.login_url = f"{self.base_url}{login_path}"

    def _check_success(self, response):
        """Check if login was successful (customize this for your target)"""
        # This is a basic check - you'll need to customize based on your target
        # Look for elements that indicate successful login
        failure_indicators = ["incorrect", "invalid", "error", "failed", "wrong"]
        response_text = response.text.lower()

        # If none of the failure indicators are present, assume success
        return not any(indicator in response_text for indicator in failure_indicators)

    def scan(self):
        """Perform HTTP form brute force scan"""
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
                    # Prepare login data
                    data = {
                        "username": username,
                        "password": password,
                        "submit": "Login"  # Common submit button name
                    }

                    # Send request
                    if self.method == "post":
                        response = requests.post(
                            self.login_url,
                            data=data,
                            timeout=10,
                            allow_redirects=True
                        )
                    else:
                        response = requests.get(
                            self.login_url,
                            params=data,
                            timeout=10,
                            allow_redirects=True
                        )

                    # Check if login was successful
                    success = self._check_success(response)

                except RequestException as e:
                    print(f"HTTP request error: {e}")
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
