"""
เขียบนโปรแกรมแปลงตัวเลยเป็นคำอ่านภาษาไทย

[Input]
number: positive number rang from 0 to 10_000_000

[Output]
num_text: string of thai number call

[Example 1]
input = 101
output = หนึ่งร้อยเอ็ด

[Example 2]
input = -1
output = number can not less than 0
"""


class Solution:
    thaiNumberDict: dict = {
        1: "หนึ่ง",
        2: "สอง",
        3: "สาม",
        4: "สี่",
        5: "ห้า",
        6: "หก",
        7: "เจ็ด",
        8: "แปด",
        9: "เก้า",
    }
    thaiLogTenDict: dict = {
        0: "",
        1: "สิบ",
        2: "ร้อย",
        3: "พัน",
        4: "หมื่น",
        5: "แสน",
        6: "ล้าน",
    }

    def number_to_thai(self, number: int) -> str:
        if number < 0:
            return "number can not less than 0"
        if number == 0:
            return "ศูนย์"
        if number == 1:
            return "หนึ่ง"

        output: str = ""

        millionChunks: list = self.chunk_million(number)
        for i in range(len(millionChunks)):
            chunk = millionChunks[i]
            output = self.process_million_chunk(chunk, i == 0) + output

        return output

    # Chunk from right to left
    def chunk_million(self, number: int) -> list:
        millionChunks: list = []
        while number > 0:
            millionChunks.append(number % 1000000)
            number //= 1000000
        return millionChunks

    def process_million_chunk(self, number: int, isRightMostChunk: bool = False) -> str:
        originalNumber: int = number
        output: str = ""

        digitIndex: int = 0
        while number > 0:
            digit: int = number % 10
            output = self.resolve_digit_string(digit, digitIndex, originalNumber) + output
            number //= 10
            digitIndex += 1

        if not isRightMostChunk:
            output += "ล้าน"

        return output

    def resolve_digit_string(self, digit: int, digitIndex: int, number: int) -> str:
        if digit == 0:
            return ""
        if digit == 1 and digitIndex == 0 and number > 10:
            return "เอ็ด"
        elif digit == 1 and digitIndex == 1:
            return self.thaiLogTenDict[digitIndex]
        elif digit == 2 and digitIndex == 1:
            return "ยี่" + self.thaiLogTenDict[digitIndex]
        return self.thaiNumberDict[digit] + self.thaiLogTenDict[digitIndex]

if __name__ == "__main__":
    solution = Solution()
    # Example 1 has incorrect output. It should be 5, not 4.
    print(solution.number_to_thai(101))
    print(solution.number_to_thai(0))
    print(solution.number_to_thai(-1))
    print(solution.number_to_thai(1300000))
    print(solution.number_to_thai(90564711023821))