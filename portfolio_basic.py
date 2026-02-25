from dataclasses import dataclass, field
from typing import Dict, List
from datetime import datetime

@dataclass
class Transaction:
    timestamp: datetime
    action: str  # e.g., "DEPOSIT", "WITHDRAW", "BUY", "SELL"
    ticker: str = ""
    qty: float = 0.0
    price: float = 0.0
    amount: float = 0.0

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
    realized_pl: float = 0.0  # Tracks locked-in profits/losses
    positions: Dict[str, Position] = field(default_factory=dict)
    history: List[Transaction] = field(default_factory=list)

    def _log_transaction(self, action: str, ticker: str = "", qty: float = 0.0, price: float = 0.0, amount: float = 0.0):
        txn = Transaction(
            timestamp=datetime.now(),
            action=action,
            ticker=ticker,
            qty=qty,
            price=price,
            amount=amount
        )
        self.history.append(txn)

    def deposit_cash(self, amount: float) -> None:
        if amount <= 0:
            raise ValueError("Deposit must be positive")
        self.cash += amount
        self._log_transaction(action="DEPOSIT", amount=amount)

    def withdraw_cash(self, amount: float) -> None:
        if amount <= 0:
            raise ValueError("Withdrawal must be positive")
        if amount > self.cash:
            raise ValueError("Not enough cash")
        self.cash -= amount
        self._log_transaction(action="WITHDRAW", amount=amount)

    def buy(self, ticker: str, qty: float, price: float) -> None:
        cost = qty * price
        if cost > self.cash:
            raise ValueError("Not enough cash to buy")
        self.cash -= cost

        ticker = ticker.upper()
        if ticker not in self.positions:
            self.positions[ticker] = Position(ticker=ticker)
        self.positions[ticker].update_for_buy(qty, price)
        self._log_transaction(action="BUY", ticker=ticker, qty=qty, price=price, amount=-cost)

    def sell(self, ticker: str, qty: float, price: float) -> float:
        ticker = ticker.upper()
        if ticker not in self.positions:
            raise ValueError("No such position")
        position = self.positions[ticker]

        # Calculate realized P/L before updating the position
        avg_cost = position.avg_price
        trade_pl = (price - avg_cost) * qty
        self.realized_pl += trade_pl

        position.update_for_sell(qty)
        proceeds = qty * price
        self.cash += proceeds

        self._log_transaction(action="SELL", ticker=ticker, qty=qty, price=price, amount=proceeds)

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

    def show_history(self) -> None:
        print("\n=== TRANSACTION HISTORY ===")
        if not self.history:
            print("  (no transactions yet)")
        for txn in self.history:
            time_str = txn.timestamp.strftime("%Y-%m-%d %H:%M:%S")
            if txn.action in ["DEPOSIT", "WITHDRAW"]:
                print(f"[{time_str}] {txn.action}: ${txn.amount:.2f}")
            else:
                print(f"[{time_str}] {txn.action} {txn.qty} {txn.ticker} @ ${txn.price:.2f} (Total: ${abs(txn.amount):.2f})")
        print("===========================\n")

    def summary(self, prices: Dict[str, float]) -> None:
        print("\n=== PORTFOLIO SUMMARY ===")
        print(f"Cash: ${self.cash:.2f}")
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
                    f"avg_price=${position.avg_price:.2f}, "
                    f"mkt_price=${price:.2f}, value=${value:.2f}, Unrlzd P/L=${pl:.2f}"
                )
        total_mv = self.market_value(prices)
        total_val = self.total_value(prices)
        total_unrealized_pl = self.unrealized_pl(prices)
        
        print("\nPerformance & Totals:")
        print(f"  Market value (positions): ${total_mv:.2f}")
        print(f"  Total value (cash + positions): ${total_val:.2f}")
        print(f"  Unrealized P/L (Active): ${total_unrealized_pl:.2f}")
        print(f"  Realized P/L (Closed): ${self.realized_pl:.2f}")
        print(f"  Total Net Profit/Loss: ${(total_unrealized_pl + self.realized_pl):.2f}")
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
        print("  6) Show transaction history")
        print("  7) Quit")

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
                print(f"Sold {qty} {ticker} for ${proceeds:.2f}")

            elif choice == "5":
                prices: Dict[str, float] = {}
                for ticker in portfolio.positions.keys():
                    price = float(input(f"Current market price for {ticker}: "))
                    prices[ticker] = price
                portfolio.summary(prices)
                
            elif choice == "6":
                portfolio.show_history()

            elif choice == "7":
                print("Goodbye.")
                break

            else:
                print("Invalid option, try again.")

        except ValueError as ve:
            # More specific error handling for parsing floats
            print(f"Input Error: Please ensure you are entering valid numbers. ({ve})")
        except Exception as e:
            print(f"Error: {e}")


if __name__ == "__main__":
    main()