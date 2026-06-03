class Config:
    def __init__(self):
        self.language = "en"
        self.base_url = f"https://{self.language}.wikipedia.org/wiki"

    def switch_language(self):
        self.language = "sr" if self.language == "en" else "en"
        self.base_url = f"https://{self.language}.wikipedia.org/wiki"


config = Config()