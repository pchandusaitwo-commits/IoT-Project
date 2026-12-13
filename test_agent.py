import asyncio
import json
import time

from database.repository import get_intrusions

from agents.workflow import investigation_graph


async def main():

    events = get_intrusions(limit=1)

    if not events:

        print("No intrusion events found")

        return

    event = events[0]

    initial_state = {
        "event_id": event["id"],
        "intrusion_event": event
    }

    start = time.perf_counter()

    result = await investigation_graph.ainvoke(
        initial_state
    )

    elapsed = time.perf_counter() - start

    print(
        json.dumps(
            result["investigation_report"],
            indent=4
        )
    )

    print(f"\nInvestigation time: {elapsed:.2f}s")


if __name__ == "__main__":

    asyncio.run(main())