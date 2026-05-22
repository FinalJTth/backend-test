"""
เขียบนโปรแกรมหา index ของตัวเลขที่มีค่ามากที่สุดใน list

[Input]
numbers: list of numbers

[Output]
index: index of maximum number in list

[Example 1]
input = [1,2,1,3,5,6,4]
output = 4

[Example 2]
input = []
output = list can not blank
"""


class Solution:

    def find_max_index(self, numbers: list) -> int | str:
        if len(numbers) == 0:
            return "list can not blank"

        maxIndex: int = 0
        for i in range(len(numbers)):
            if numbers[i] > numbers[maxIndex]:
                maxIndex = i

        return maxIndex

if __name__ == "__main__":
    solution = Solution()
    # Example 1 has incorrect output. It should be 5, not 4.
    print(solution.find_max_index([1,2,1,3,5,6,4]))
    print(solution.find_max_index([]))
    print(solution.find_max_index([1,2,3,4,5,6,7,8,9,10]))
    print(solution.find_max_index([10,9,8,7,6,5,4,3,2,1]))