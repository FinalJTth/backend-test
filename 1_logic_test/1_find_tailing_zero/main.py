"""
เขียบนโปรแกรมหาจำนวนเลข 0 ที่ออยู่ติดกันหลังสุดของค่า factorial โดยห้ามใช้ function from math

[Input]
number: as an integer

[Output]
count: count of tailing zero as an integer

[Example 1]
input = 7
output = 1

[Example 2]
input = -10
output = number can not be negative
"""


class Solution:

    def find_tailing_zeroes(self, number: int) -> int | str:
        if number < 0:
            return "number can not be negative"

        divider: int = 5
        fiveCounter: int = 0

        while divider <= number:
            fiveCounter += number // divider
            divider *= 5

        return fiveCounter

if __name__ == "__main__":
    solution = Solution()
    print(solution.find_tailing_zeroes(7))
    print(solution.find_tailing_zeroes(-10))
    print(solution.find_tailing_zeroes(25))
    print(solution.find_tailing_zeroes(625))