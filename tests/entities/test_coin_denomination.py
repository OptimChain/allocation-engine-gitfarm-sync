from trading_system.entities.CoinDenomination import CoinDenomination, CoinCollection


class TestCoinDenomination:
    def test_all_denominations_exist(self):
        assert CoinDenomination.PENNY.value == 0.01
        assert CoinDenomination.NICKEL.value == 0.05
        assert CoinDenomination.DIME.value == 0.10
        assert CoinDenomination.QUARTER.value == 0.25

    def test_count(self):
        assert len(CoinDenomination) == 4


class TestCoinCollection:
    def test_empty_collection(self):
        collection = CoinCollection()
        assert collection.total_value() == 0.0
        assert collection.total_coins() == 0

    def test_initial_counts(self):
        collection = CoinCollection(pennies=7, nickels=9, dimes=8, quarters=8)
        assert collection.get_count(CoinDenomination.PENNY) == 7
        assert collection.get_count(CoinDenomination.NICKEL) == 9
        assert collection.get_count(CoinDenomination.DIME) == 8
        assert collection.get_count(CoinDenomination.QUARTER) == 8

    def test_total_value(self):
        collection = CoinCollection(pennies=7, nickels=9, dimes=8, quarters=8)
        assert collection.total_value() == 3.32

    def test_total_coins(self):
        collection = CoinCollection(pennies=7, nickels=9, dimes=8, quarters=8)
        assert collection.total_coins() == 32

    def test_add_coins(self):
        collection = CoinCollection()
        collection.add(CoinDenomination.QUARTER, 4)
        collection.add(CoinDenomination.DIME, 3)
        assert collection.get_count(CoinDenomination.QUARTER) == 4
        assert collection.get_count(CoinDenomination.DIME) == 3
        assert collection.total_value() == 1.30

    def test_add_single_coin(self):
        collection = CoinCollection()
        collection.add(CoinDenomination.PENNY)
        assert collection.get_count(CoinDenomination.PENNY) == 1
        assert collection.total_value() == 0.01

    def test_get_state(self):
        collection = CoinCollection(pennies=7, nickels=9, dimes=8, quarters=8)
        state = collection.get_state()
        assert state["pennies"] == 7
        assert state["nickels"] == 9
        assert state["dimes"] == 8
        assert state["quarters"] == 8
        assert state["total_value"] == 3.32
        assert state["total_coins"] == 32

    def test_single_denomination(self):
        collection = CoinCollection(quarters=4)
        assert collection.total_value() == 1.00

    def test_floating_point_precision(self):
        collection = CoinCollection(dimes=3)
        assert collection.total_value() == 0.30
