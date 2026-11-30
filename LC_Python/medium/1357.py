class Cashier:
    def __init__(self, n: int, discount: int, products: list[int], prices: list[int]):
        self.n = n
        self.curr_customer = 0
        self.discount_multiplier = (100 - discount) / 100

        self.price = {}
        for idx in range(len(products)):
            self.price[products[idx]] = prices[idx]

    def getBill(self, product: list[int], amount: list[int]) -> float:
        bill = 0
        for idx in range(len(product)):
            bill += self.price[product[idx]] * amount[idx]

        self.curr_customer += 1
        if self.curr_customer % self.n == 0:
            bill *= self.discount_multiplier

        return bill


# Your Cashier object will be instantiated and called as such:
# obj = Cashier(n, discount, products, prices)
# param_1 = obj.getBill(product,amount)
