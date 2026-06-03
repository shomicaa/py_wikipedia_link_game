class Config:
    def __init__(self):
        self.language = "en"
        self.base_url = f"https://{self.language}.wikipedia.org/wiki"
        self.reference_count = 24

    def switch_language(self):
        self.language = "sr" if self.language == "en" else "en"
        self.base_url = f"https://{self.language}.wikipedia.org/wiki"


config = Config()