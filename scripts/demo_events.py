#!/usr/bin/env python3
"""
Demo script to show event-driven mechanism in action.
Run this after starting the server with: ./scripts/start_dev.sh
"""
import asyncio
import httpx
from app.core.event_bus import EventBus
from typing import Dict, Any


async def demo_event_system():
    """Demonstrate the event system with custom handlers."""
    
    # Create event bus
    event_bus = EventBus()
    
    # Track events
    events_log = []
    
    # Define test event handlers
    async def analytics_handler(event_name: str, payload: Dict[str, Any]) -> None:
        msg = f"📊 [ANALYTICS] Tracking event: {event_name} - User: {payload.get('email')}"
        print(msg)
        events_log.append(msg)
    
    async def cache_invalidation_handler(event_name: str, payload: Dict[str, Any]) -> None:
        msg = f"🗑️  [CACHE] Invalidating cache for user ID: {payload.get('user_id')}"
        print(msg)
        events_log.append(msg)
    
    async def audit_log_handler(event_name: str, payload: Dict[str, Any]) -> None:
        msg = f"📝 [AUDIT] New user registered: {payload.get('email')} (ID: {payload.get('user_id')})"
        print(msg)
        events_log.append(msg)
    
    async def metrics_handler(event_name: str, payload: Dict[str, Any]) -> None:
        msg = f"📈 [METRICS] Incrementing user_created counter"
        print(msg)
        events_log.append(msg)
    
    print("=" * 60)
    print("🎯 Event-Driven System Demo")
    print("=" * 60)
    print()
    
    # Subscribe handlers to user.created event
    print("1️⃣  Subscribing event handlers...")
    event_bus.subscribe("user.created", analytics_handler)
    event_bus.subscribe("user.created", cache_invalidation_handler)
    event_bus.subscribe("user.created", audit_log_handler)
    event_bus.subscribe("user.created", metrics_handler)
    print("   ✅ 4 handlers subscribed to 'user.created' event")
    print()
    
    # Simulate publishing an event
    print("2️⃣  Publishing 'user.created' event...")
    print()
    await event_bus.publish(
        "user.created",
        {
            "user_id": 123,
            "email": "alice@example.com"
        }
    )
    print()
    
    # Show results
    print("3️⃣  Event handlers executed:")
    print(f"   Total handlers called: {len(events_log)}")
    print()
    
    # Test multiple events
    print("4️⃣  Publishing multiple events in sequence...")
    print()
    
    for i, email in enumerate(["bob@example.com", "charlie@example.com"], start=124):
        events_log.clear()
        await event_bus.publish(
            "user.created",
            {"user_id": i, "email": email}
        )
        await asyncio.sleep(0.1)
    
    print()
    
    # Test global handler
    print("5️⃣  Testing global event handler (receives ALL events)...")
    
    global_events = []
    async def global_logger(event_name: str, payload: Dict[str, Any]) -> None:
        global_events.append(event_name)
        print(f"   🌍 [GLOBAL] Received event: {event_name}")
    
    event_bus.subscribe_all(global_logger)
    print()
    
    await event_bus.publish("user.created", {"user_id": 999, "email": "test@example.com"})
    await event_bus.publish("user.updated", {"user_id": 999})
    await event_bus.publish("user.deleted", {"user_id": 999})
    
    print()
    print(f"   Global handler received {len(global_events)} events: {global_events}")
    print()
    
    # Test error resilience
    print("6️⃣  Testing error resilience...")
    
    async def failing_handler(event_name: str, payload: Dict[str, Any]) -> None:
        print("   💥 [ERROR] This handler will fail!")
        raise Exception("Handler error!")
    
    async def working_handler(event_name: str, payload: Dict[str, Any]) -> None:
        print("   ✅ [SUCCESS] This handler works fine")
    
    event_bus.subscribe("test.event", failing_handler)
    event_bus.subscribe("test.event", working_handler)
    
    print()
    await event_bus.publish("test.event", {})
    print("   ✅ Event published successfully despite handler failure")
    print()
    
    print("=" * 60)
    print("✨ Demo Complete!")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(demo_event_system())
