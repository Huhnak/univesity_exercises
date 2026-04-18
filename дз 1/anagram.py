def is_anagram(s1, s2):
    return sorted(s1) == sorted(s2)

str1 = input()
str2 = input()
print("YES" if is_anagram(str1, str2) else "NO")