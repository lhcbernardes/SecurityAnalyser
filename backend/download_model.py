from gpt4all import GPT4All
import os

def download_model():
    print("Starting download of mistral-7b-openorca.Q4_0.gguf...")
    # This triggers the download
    model = GPT4All("mistral-7b-openorca.Q4_0.gguf")
    print("\nDownload complete!")

if __name__ == "__main__":
    download_model()
