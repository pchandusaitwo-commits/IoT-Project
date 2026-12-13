import asyncio
import threading
import queue

from database.repository import (
    get_intrusion_by_id,
    update_investigation
)

from agents.workflow import investigation_graph


class InvestigationService:

    def __init__(self):

        self.queue = queue.Queue()

        self.thread = None

        self.running = False


    def start(self):

        if self.thread and self.thread.is_alive():
            return

        self.running = True

        self.thread = threading.Thread(
            target=self.run,
            daemon=True
        )

        self.thread.start()

        print("Investigation service started")


    def submit(self, event_id: int):

        self.queue.put(event_id)

        print(f"Investigation queued: Event {event_id}")


    async def investigate(self, event_id: int):

        event = await asyncio.to_thread(
            get_intrusion_by_id,
            event_id
        )

        if event is None:
            return

        if event["investigation_status"] == "completed":
            return

        await asyncio.to_thread(
            update_investigation,
            event_id,
            "processing"
        )

        initial_state = {
            "event_id": event_id,
            "intrusion_event": event
        }

        result = await asyncio.wait_for(
            investigation_graph.ainvoke(initial_state),
            timeout=120
        )

        report = result["investigation_report"]

        await asyncio.to_thread(
            update_investigation,
            event_id,
            "completed",
            report
        )

        print(
            f"Investigation completed: Event {event_id}"
        )


    async def worker(self):

        while self.running:

            try:

                event_id = await asyncio.to_thread(
                    self.queue.get,
                    True,
                    1
                )

            except queue.Empty:

                continue

            try:

                await self.investigate(event_id)

            except Exception as error:

                print(
                    f"Investigation failed for "
                    f"Event {event_id}: {error}"
                )

                try:

                    await asyncio.to_thread(
                        update_investigation,
                        event_id,
                        "failed"
                    )

                except Exception as db_error:

                    print(
                        f"Status update failed: {db_error}"
                    )

            finally:

                self.queue.task_done()


    def run(self):

        asyncio.run(self.worker())


    def stop(self):

        self.running = False

        if self.thread:

            self.thread.join(timeout=5)


investigation_service = InvestigationService()