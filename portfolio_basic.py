from dataclasses import dataclass, field
from typing import Dict


@dataclass
class Position:
    ticker: str
    quantity: float = 0.0
    avg_price: float = 0.0  # average cost per share

    def update_for_buy(self, qty: float, price: float) -> None:
        if qty <= 0:
            raise ValueError("Buy quantity must be positive")

        total_cost_before = self.avg_price * self.quantity
        total_cost_new = total_cost_before + price * qty
        self.quantity += qty
        self.avg_price = total_cost_new / self.quantity

    def update_for_sell(self, qty: float) -> None:
        if qty <= 0:
            raise ValueError("Sell quantity must be positive")
        if qty > self.quantity:
            raise ValueError("Cannot sell more than current quantity")
        self.quantity -= qty


@dataclass
class Portfolio:
    cash: float = 0.0
    positions: Dict[str, Position] = field(default_factory=dict)

    def deposit_cash(self, amount: float) -> None:
        if amount <= 0:
            raise ValueError("Deposit must be positive")
        self.cash += amount

    def withdraw_cash(self, amount: float) -> None:
        if amount <= 0:
            raise ValueError("Withdrawal must be positive")
        if amount > self.cash:
            raise ValueError("Not enough cash")
        self.cash -= amount

    def buy(self, ticker: str, qty: float, price: float) -> None:
        cost = qty * price
        if cost > self.cash:
            raise ValueError("Not enough cash to buy")
        self.cash -= cost

        ticker = ticker.upper()
        if ticker not in self.positions:
            self.positions[ticker] = Position(ticker=ticker)
        self.positions[ticker].update_for_buy(qty, price)

    def sell(self, ticker: str, qty: float, price: float) -> float:
        ticker = ticker.upper()
        if ticker not in self.positions:
            raise ValueError("No such position")
        position = self.positions[ticker]

        position.update_for_sell(qty)
        proceeds = qty * price
        self.cash += proceeds

        if position.quantity == 0:
            del self.positions[ticker]

        return proceeds

    def market_value(self, prices: Dict[str, float]) -> float:
        total = 0.0
        for ticker, position in self.positions.items():
            price = prices.get(ticker.upper(), 0.0)
            total += position.quantity * price
        return total

    def total_value(self, prices: Dict[str, float]) -> float:
        return self.cash + self.market_value(prices)

    def unrealized_pl(self, prices: Dict[str, float]) -> float:
        pl = 0.0
        for ticker, position in self.positions.items():
            price = prices.get(ticker.upper(), 0.0)
            pl += (price - position.avg_price) * position.quantity
        return pl

    def summary(self, prices: Dict[str, float]) -> None:
        print("\n=== PORTFOLIO SUMMARY ===")
        print(f"Cash: {self.cash:.2f}")
        print("\nHoldings:")
        if not self.positions:
            print("  (no positions)")
        else:
            for ticker, position in self.positions.items():
                price = prices.get(ticker.upper(), 0.0)
                value = position.quantity * price
                pl = (price - position.avg_price) * position.quantity
                print(
                    f"  {ticker}: qty={position.quantity:.2f}, "
                    f"avg_price={position.avg_price:.2f}, "
                    f"mkt_price={price:.2f}, value={value:.2f}, P/L={pl:.2f}"
                )
        total_mv = self.market_value(prices)
        total_val = self.total_value(prices)
        total_pl = self.unrealized_pl(prices)
        print("\nTotals:")
        print(f"  Market value (positions): {total_mv:.2f}")
        print(f"  Total value (cash + positions): {total_val:.2f}")
        print(f"  Unrealized P/L: {total_pl:.2f}")
        print("=========================\n")


def main():
    portfolio = Portfolio()
    print("Basic Portfolio Manager (no real-time prices, demo only)")
    while True:
        print("Choose an option:")
        print("  1) Deposit cash")
        print("  2) Withdraw cash")
        print("  3) Buy stock")
        print("  4) Sell stock")
        print("  5) Show summary")
        print("  6) Quit")

        choice = input("> ").strip()

        try:
            if choice == "1":
                amount = float(input("Deposit amount: "))
                portfolio.deposit_cash(amount)

            elif choice == "2":
                amount = float(input("Withdrawal amount: "))
                portfolio.withdraw_cash(amount)

            elif choice == "3":
                ticker = input("Ticker: ").strip()
                qty = float(input("Quantity to buy: "))
                price = float(input("Buy price: "))
                portfolio.buy(ticker, qty, price)

            elif choice == "4":
                ticker = input("Ticker: ").strip()
                qty = float(input("Quantity to sell: "))
                price = float(input("Sell price: "))
                proceeds = portfolio.sell(ticker, qty, price)
                print(f"Sold {qty} {ticker} for {proceeds:.2f}")

            elif choice == "5":
                prices: Dict[str, float] = {}
                for ticker in portfolio.positions.keys():
                    price = float(
                        input(f"Current market price for {ticker}: ")
                    )
                    prices[ticker] = price
                portfolio.summary(prices)

            elif choice == "6":
                print("Goodbye.")
                break

            else:
                print("Invalid option, try again.")

        except Exception as e:
            print(f"Error: {e}")


if __name__ == "__main__":
    main()

