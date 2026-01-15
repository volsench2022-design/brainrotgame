# ...existing code...
import json
import os
import time
import threading

SAVE_FILE = "brainrot_save.json"

class BrainrotGame:
    def __init__(self):
        self.points = 0
        self.click_multiplier = 1
        self.passive_income = 0
        self.upgrades = {
            "sigma_aura": {"count": 0, "cost": 100, "income": 10},
            "click_power": {"count": 0, "cost": 50, "multiplier": 1.5},
        }
        self.load_game()
        self._passive_thread = threading.Thread(target=self._passive_income_loop, daemon=True)
        self._running = True
        self._passive_thread.start()

    def _passive_income_loop(self):
        while self._running:
            time.sleep(1)
            self.points += self.passive_income

    def click(self):
        self.points += self.click_multiplier
        return self.click_multiplier

    def buy_upgrade(self, upgrade_name):
        if upgrade_name not in self.upgrades:
            return False, "Невідомий апгрейд"
        upg = self.upgrades[upgrade_name]
        if self.points < upg["cost"]:
            return False, f"Недостатньо точок. Потрібно {upg['cost']}, у тебе {self.points}"
        self.points -= upg["cost"]
        upg["count"] += 1
        if "income" in upg:
            self.passive_income += upg["income"]
        if "multiplier" in upg:
            self.click_multiplier *= upg["multiplier"]
        upg["cost"] = int(upg["cost"] * 1.15)  # cost scales
        return True, f"Куплено {upgrade_name}! x{upg['count']}"

    def save_game(self):
        data = {
            "points": self.points,
            "click_multiplier": self.click_multiplier,
            "passive_income": self.passive_income,
            "upgrades": self.upgrades,
        }
        try:
            with open(SAVE_FILE, "w") as f:
                json.dump(data, f)
        except Exception as e:
            print(f"Помилка збереження: {e}")

    def load_game(self):
        if os.path.exists(SAVE_FILE):
            try:
                with open(SAVE_FILE, "r") as f:
                    data = json.load(f)
                self.points = data.get("points", 0)
                self.click_multiplier = data.get("click_multiplier", 1)
                self.passive_income = data.get("passive_income", 0)
                self.upgrades = data.get("upgrades", self.upgrades)
            except Exception as e:
                print(f"Помилка завантаження: {e}")

    def shutdown(self):
        self._running = False
        self.save_game()

    def status(self):
        return (
            f"\n=== BRAINROT KLIKER ===\n"
            f"Точки: {int(self.points)}\n"
            f"Мультиплікатор клікіння: x{self.click_multiplier:.1f}\n"
            f"Пасивний дохід: +{int(self.passive_income)}/сек\n"
        )

def main():
    game = BrainrotGame()
    print("Brainrot Kliker — Розвивай свій мозок!\n")
    print("Команди: click/k, upgrades/u, status/s, save, quit/q")
    try:
        while True:
            cmd = input("\n> ").strip().lower()
            if cmd in ("k", "click"):
                gain = game.click()
                print(f"Клік! +{gain} точок (всього: {int(game.points)})")
            elif cmd in ("u", "upgrades"):
                print("\nДоступні апгрейди:")
                for name, upg in game.upgrades.items():
                    print(f"  {name}: вартість {upg['cost']}, куплено x{upg['count']}")
                upgrade_name = input("Яку купити? ").strip().lower()
                ok, msg = game.buy_upgrade(upgrade_name)
                print(msg)
            elif cmd in ("s", "status"):
                print(game.status())
            elif cmd == "save":
                game.save_game()
                print("Гра збережена.")
            elif cmd in ("q", "quit"):
                game.shutdown()
                print("До побачення!")
                break
            else:
                print("Невідома команда. Спробуй: k, u, s, save, q")
    except KeyboardInterrupt:
        game.shutdown()
        print("\nПерервано.")

if __name__ == "__main__":
    main()
# ...existing code...