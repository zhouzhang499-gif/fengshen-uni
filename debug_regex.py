import re

text = "你运转周天，只觉浑身舒泰，已然是筑基中期修为了。"
short_name = "筑基"

prefix = "(?:晋升|踏入|步入|成就|修成|证得|成为|变为|已是|已然是)"
pattern = f"{prefix}.*?{short_name}"

print(f"Text: {text}")
print(f"Short Name: {short_name}")
print(f"Pattern: {pattern}")

match = re.search(pattern, text)
print(f"Match: {match}")

if match:
    print("MATCH SUCCESS")
else:
    print("MATCH FAILED")
