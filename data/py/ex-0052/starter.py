text = "deep learning"
text.replace("deep", "machine")       # result thrown away
print(text)
text = text.replace("deep", "machine") # result kept
print(text)
print(text.count("n"), text.upper(), "learn" in text)
