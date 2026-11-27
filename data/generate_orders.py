"""Re-create synthetic fixtures with seed 42 and a frozen demo clock."""
import json
import random
from datetime import datetime, timedelta
from pathlib import Path

DATA = Path(__file__).resolve().parent
POLICY = json.loads((DATA / "delay_policy.json").read_text(encoding="utf-8"))
NOW = datetime.fromisoformat(POLICY["clock"])
RNG = random.Random(42)


def time(hours):
    return (NOW + timedelta(hours=hours)).isoformat(timespec="minutes")


def fixture(number, *, delay=72, scan=12, movement=None, etas=(0, 24),
            status="IN_TRANSIT", reason=None, benefit_used=False, owner="demo-buyer"):
    location = RNG.choice(["Kho Bắc", "Kho Trung tâm", "Bưu cục Nam"])
    return {
        "id": f"DEMO-{number}", "owner": owner, "status": status,
        "promised_at": time(-delay) if delay is not None else None,
        "eta_history": [time(hour) for hour in etas],
        "tracking": {"at": time(-scan), "location": location, "reason": reason},
        "last_movement_at": time(-movement if movement is not None else -scan),
        "benefit_used": benefit_used,
    }


def main():
    orders = [
        fixture(1001, reason="Điều phối tuyến giao", etas=(-24, 24)),
        fixture(1002, delay=47, scan=50, movement=80, etas=()),
        fixture(1003, delay=48, status="DELIVERY_FAILED", etas=(), reason="Lần giao gần nhất không thành công"),
        fixture(1004, delay=45, status="DELIVERED", etas=()),
        fixture(1005, delay=144, status="CANCELLED_RISK", etas=()),
        fixture(1006, delay=120),
        fixture(1007, delay=48, benefit_used=True),
        fixture(1008, delay=None, etas=()),
        fixture(1009, delay=23, etas=(30,)),
        fixture(1010, delay=24, scan=48, movement=72, etas=(48,)),
        fixture(1011, delay=25, scan=49, movement=72, etas=(48,)),
        fixture(1012, delay=71, etas=(-24, 24, 0, 48)),
        fixture(1013, delay=119),
        fixture(1014, delay=35, owner="other-demo-buyer"),
        fixture(1015, delay=27, etas=()),
        fixture(1016, delay=24, scan=6, movement=73, etas=()),
    ]
    orders.extend(fixture(n, delay=RNG.randrange(24, 120), scan=RNG.randrange(4, 46))
                  for n in range(1017, 1033))
    (DATA / "demo_orders.json").write_text(
        json.dumps(orders, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
