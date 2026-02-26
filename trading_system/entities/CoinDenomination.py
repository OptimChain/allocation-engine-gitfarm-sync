from enum import Enum


class CoinDenomination(Enum):
    PENNY = 0.01
    NICKEL = 0.05
    DIME = 0.10
    QUARTER = 0.25


class CoinCollection:
    def __init__(self, pennies=0, nickels=0, dimes=0, quarters=0):
        self.counts = {
            CoinDenomination.PENNY: pennies,
            CoinDenomination.NICKEL: nickels,
            CoinDenomination.DIME: dimes,
            CoinDenomination.QUARTER: quarters,
        }

    def total_value(self):
        return round(
            sum(denom.value * count for denom, count in self.counts.items()), 2
        )

    def total_coins(self):
        return sum(self.counts.values())

    def add(self, denomination, count=1):
        self.counts[denomination] = self.counts.get(denomination, 0) + count

    def get_count(self, denomination):
        return self.counts.get(denomination, 0)

    def get_state(self):
        return {
            "pennies": self.counts[CoinDenomination.PENNY],
            "nickels": self.counts[CoinDenomination.NICKEL],
            "dimes": self.counts[CoinDenomination.DIME],
            "quarters": self.counts[CoinDenomination.QUARTER],
            "total_value": self.total_value(),
            "total_coins": self.total_coins(),
        }
