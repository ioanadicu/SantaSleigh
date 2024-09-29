sentence = input("Please write a sentence: ")

# 1 - Count the number of words in the sentence.
wordList = sentence.split()
print("The number of words in the sentence is:", len(sentence.split()))

# 2 - Reverse the order of the words in the sentence.
print("The reversed sentence is:", end = " ")
for word in reversed(wordList):
    print(word, end = " ")
print()

# 3 - Convert the sentence to uppercase.
copySentence = sentence
print("The UPPERCASE sentence is: ", copySentence.upper())

# 4 - Replace all vowels in the sentence with asterisks (*)
vowels = "aAeEiIoOuU"
for vowel in vowels:
    sentence = sentence.replace(vowel, "*")
print("The sencence with the vowels replaced is: ", sentence)