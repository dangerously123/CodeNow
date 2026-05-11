#!/usr/bin/env python3
"""
Create venue tables using SQLAlchemy
"""
import asyncio
from app.db.database import Base, engine
from app.models.venue import Venue, VenueFacility


async def create_venue_tables():
    """Create venue tables"""
    print("Creating venue tables...")
    
    # Create all tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    print("✓ Venue tables created successfully!")


if __name__ == "__main__":
    try:
        asyncio.run(create_venue_tables())
        print("\nVenue tables creation completed!")
    except Exception as e:
        print(f"\n✗ Error: {e}")
