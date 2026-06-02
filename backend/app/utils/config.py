import os
import json

class Config:

    def __init__(self):
        self.language = "en"
        self.base_url = f"https://{self.language}.wikipedia.org/wiki"

    def switch_language(self):
        self.language = "en" if self.language == "sr" else "en"
        self.base_url = f"https://{self.language}.wikipedia.org/wiki"