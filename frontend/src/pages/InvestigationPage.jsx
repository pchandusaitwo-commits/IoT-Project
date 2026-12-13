import { useEffect, useState } from "react";

import {
  Shield,
  LoaderCircle,
  AlertTriangle,
  RefreshCw
} from "lucide-react";

import InvestigationReport from "../components/InvestigationReport";


export default function InvestigationPage({ eventId }) {

  const [event, setEvent] = useState(null);

  const [loading, setLoading] = useState(true);

  const [error, setError] = useState(null);


  useEffect(() => {

    let stopped = false;

    let timer;

    const controller = new AbortController();


    async function fetchInvestigation() {

      try {

        const response = await fetch(
          `http://127.0.0.1:8000/investigations/${eventId}`,
          { signal: controller.signal }
        );

        if (!response.ok) {
          throw new Error(
            `Unable to retrieve investigation (${response.status})`
          );
        }

        const data = await response.json();

        if (stopped) return;

        setEvent(data);

        setError(null);

        setLoading(false);


        if (
          data.investigation_status === "pending" ||
          data.investigation_status === "processing"
        ) {

          timer = setTimeout(
            fetchInvestigation,
            2000
          );

        }

      } catch (err) {

        if (stopped) return;

        setError(err.message);

        setLoading(false);

      }

    }


    fetchInvestigation();


    return () => {

      stopped = true;

      controller.abort();

      clearTimeout(timer);

    };

  }, [eventId]);


  return (

    <div className="min-h-screen bg-[#0b1120] text-slate-100">

      {/* Header */}

      <header className="border-b border-slate-800 bg-slate-900">

        <div className="max-w-6xl mx-auto px-6 py-5 flex justify-between items-center">

          <div className="flex items-center gap-3">

            <Shield
              size={30}
              className="text-cyan-400"
            />

            <div>

              <h1 className="text-xl font-bold">
                IoTGuard IDS
              </h1>

              <p className="text-sm text-slate-400">
                AI Security Investigation
              </p>

            </div>

          </div>

          <button
            onClick={() => window.location.reload()}
            className="flex items-center gap-2 bg-slate-800 hover:bg-slate-700 px-4 py-2 rounded-lg"
          >
            <RefreshCw size={16} />
            Refresh
          </button>

        </div>

      </header>


      <main className="max-w-6xl mx-auto p-6">

        {loading && (

          <div className="text-center py-24">

            <LoaderCircle
              className="animate-spin mx-auto text-cyan-400 mb-4"
              size={40}
            />

            <p>Loading investigation...</p>

          </div>

        )}


        {error && (

          <div className="bg-red-500/10 border border-red-500/30 rounded-xl p-6">

            <AlertTriangle className="text-red-400 mb-3" />

            <h2 className="font-semibold">
              Unable to load investigation
            </h2>

            <p className="text-slate-400 mt-2">
              {error}
            </p>

          </div>

        )}


        {event && !error && (

          <>

            {(
              event.investigation_status === "pending" ||
              event.investigation_status === "processing"
            ) && (

              <div className="bg-slate-900 border border-slate-800 rounded-xl text-center p-16">

                <LoaderCircle
                  size={48}
                  className="animate-spin text-cyan-400 mx-auto mb-5"
                />

                <h2 className="text-xl font-bold">

                  {event.investigation_status === "pending"
                    ? "Waiting for Investigation"
                    : "Investigation in Progress"}

                </h2>

                <p className="text-slate-400 mt-3">
                  Event #{event.id} — {event.device_name}
                </p>

                <p className="text-slate-400 mt-2">
                  The page will automatically update when the report is ready.
                </p>

              </div>

            )}


            {event.investigation_status === "failed" && (

              <div className="bg-red-500/10 border border-red-500/30 rounded-xl p-6">

                <h2 className="text-red-400 font-semibold">
                  Investigation Failed
                </h2>

                <p className="text-slate-400 mt-2">
                  Check the FastAPI terminal for investigation errors.
                </p>

              </div>

            )}


            {event.investigation_status === "completed" && (

              event.investigation_report ? (

                <InvestigationReport event={event} />

              ) : (

                <p>Investigation report is unavailable.</p>

              )

            )}

          </>

        )}

      </main>

    </div>

  );
}