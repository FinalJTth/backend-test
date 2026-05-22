"""
เขียบนโปรแกรมแปลงตัวเลยเป็นตัวเลข roman

[Input]
number: list of numbers

[Output]
roman_text: roman number

[Example 1]
input = 101
output = CI

[Example 2]
input = -1
output = number can not less than 0
"""


class Solution:
    symbolToValueDict: dict = {
        "M": 1000,
        "CM": 900,
        "D": 500,
        "CD": 400,
        "C": 100,
        "XC": 90,
        "L": 50,
        "XL": 40,
        "X": 10,
        "IX": 9,
        "V": 5,
        "IV": 4,
        "I": 1,
    }
    
    def number_to_roman(self, number: int) -> str:
        output: str = ""

        if number < 0:
            return "number can not less than 0"

        while number > 0:
            symbol = self.resolve_symbol(number)
            output += symbol
            number -= self.symbolToValueDict[symbol]

        return output

    def resolve_symbol(self, number: int) -> str:
        if number - 1000 >= 0:
            return "M"
        elif number - 900 >= 0:
            return "CM"
        elif number - 500 >= 0:
            return "D"
        elif number - 400 >= 0:
            return "CD"
        elif number - 100 >= 0:
            return "C"
        elif number - 90 >= 0:
            return "XC"
        elif number - 50 >= 0:
            return "L"
        elif number - 40 >= 0:
            return "XL"
        elif number - 10 >= 0:
            return "X"
        elif number - 9 >= 0:
            return "IX"
        elif number - 5 >= 0:
            return "V"
        elif number - 4 >= 0:
            return "IV"
        elif number - 1 >= 0:
            return "I"
        return ""

if __name__ == "__main__":
    solution = Solution()
    # Example 1 has incorrect output. It should be 5, not 4.
    print(solution.number_to_roman(101))
    print(solution.number_to_roman(-1))
    print(solution.number_to_roman(8))
    print(solution.number_to_roman(9))
    print(solution.number_to_roman(1994))