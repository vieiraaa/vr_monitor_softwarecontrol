"""Usage: python -m scripts.seed_admin <name> <email> <password>"""

import asyncio
import sys

from app.core.security import hash_password
from app.db.session import AsyncSessionLocal
from app.models.user import User, UserRole


async def seed_admin(name: str, email: str, password: str) -> None:
    async with AsyncSessionLocal() as session:
        user = User(
            name=name,
            email=email,
            password_hash=hash_password(password),
            role=UserRole.admin,
        )
        session.add(user)
        await session.commit()
        print(f"Admin user created: {email}")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        print("Usage: python -m scripts.seed_admin <name> <email> <password>")
        sys.exit(1)
    asyncio.run(seed_admin(sys.argv[1], sys.argv[2], sys.argv[3]))
