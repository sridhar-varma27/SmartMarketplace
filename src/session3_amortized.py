"""Session 3: dynamic-array append and amortised analysis."""


class DoublingArray:
    def __init__(self, initial_capacity=1):
        self.capacity = max(1, int(initial_capacity))
        self.data = [None] * self.capacity
        self.size = 0
        self.total_copies = 0
        self.history = []

    def append(self, value):
        copies = 0
        if self.size == self.capacity:
            new_capacity = self.capacity * 2
            new_data = [None] * new_capacity
            for i in range(self.size):
                new_data[i] = self.data[i]
                copies += 1
            self.data = new_data
            self.capacity = new_capacity
            self.total_copies += copies
        self.data[self.size] = value
        self.size += 1
        potential = 2 * self.size - self.capacity
        self.history.append({"Append": self.size, "Capacity": self.capacity,
                             "Copies This Append": copies,
                             "Total Copies": self.total_copies,
                             "Potential (2n-C)": potential,
                             "Actual Cost (1+copies)": 1 + copies})

    def values(self):
        return self.data[:self.size]


def run_growth_experiment(number_of_appends=32):
    array = DoublingArray()
    for value in range(number_of_appends):
        array.append(value)
    return array.history, {
        "appends": array.size,
        "total_copies": array.total_copies,
        "total_actual_cost": array.size + array.total_copies,
        "copies_per_append_average": array.total_copies / array.size if array.size else 0,
        "linear_copy_bound_check": array.total_copies < 2 * array.size,
    }


def accounting_explanation():
    return ("Charge each append 3 units: 1 pays for writing the new item and "
            "2 units are saved as credit. When capacity doubles, saved credits "
            "pay for copying the old items. Thus total work over n appends is O(n), "
            "and amortised append cost is O(1), although one resize append is expensive.")
