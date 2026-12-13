import {
  ShieldAlert,
  Activity,
  FileText,
  ShieldCheck,
  BookOpen,
  AlertTriangle,
  Cpu,
  Search,
  Info
} from "lucide-react";


function Section({ title, icon: Icon, children }) {
  return (
    <section className="bg-slate-900 border border-slate-800 rounded-xl p-6">
      <h2 className="flex items-center gap-3 text-xl font-semibold mb-4">
        <Icon size={21} className="text-cyan-400" />
        {title}
      </h2>

      <div className="text-slate-300 leading-relaxed">
        {children}
      </div>
    </section>
  );
}


function ListItems({ items = [] }) {
  return (
    <ul className="space-y-3">
      {items.map((item, index) => (
        <li key={index} className="flex gap-3">
          <span className="text-cyan-400">•</span>
          <span>{item}</span>
        </li>
      ))}
    </ul>
  );
}


export default function InvestigationReport({ event }) {

  const report = event.investigation_report;

  if (!report) {
    return null;
  }

  const severityColors = {
    LOW: "text-green-400 bg-green-500/10",
    MEDIUM: "text-yellow-400 bg-yellow-500/10",
    HIGH: "text-orange-400 bg-orange-500/10",
    CRITICAL: "text-red-400 bg-red-500/10"
  };

  return (
    <div className="space-y-6">

      {/* Report header */}

      <div className="bg-slate-900 border border-slate-800 rounded-xl p-6">

        <div className="flex items-center gap-4 mb-5">

          <ShieldAlert
            size={40}
            className="text-red-400"
          />

          <div>
            <p className="text-slate-400 text-sm">
              Investigation Report #{event.id}
            </p>

            <h1 className="text-2xl font-bold">
              {report.incident_title}
            </h1>
          </div>

        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">

          <div className="bg-slate-800 rounded-lg p-4">
            <p className="text-slate-400 text-sm">
              Device
            </p>

            <p className="font-semibold mt-2">
              {event.device_name}
            </p>
          </div>

          <div className="bg-slate-800 rounded-lg p-4">
            <p className="text-slate-400 text-sm">
              IP Address
            </p>

            <p className="font-mono mt-2">
              {event.device_ip}
            </p>
          </div>

          <div className="bg-slate-800 rounded-lg p-4">
            <p className="text-slate-400 text-sm">
              ML Detection Score
            </p>

            <p className="text-red-400 text-2xl font-bold mt-2">
              {(event.probability * 100).toFixed(2)}%
            </p>
          </div>

          <div className="bg-slate-800 rounded-lg p-4">
            <p className="text-slate-400 text-sm mb-2">
              Severity
            </p>

            <span
              className={`px-3 py-1 rounded-md font-semibold ${
                severityColors[report.severity] ||
                "text-slate-300"
              }`}
            >
              {report.severity}
            </span>
          </div>

        </div>

        <p className="text-sm text-slate-400 mt-5">
          Detected at: {new Date(event.timestamp).toLocaleString()}
        </p>

      </div>


      <Section title="Executive Summary" icon={FileText}>
        {report.executive_summary}
      </Section>


      <Section title="Threat Assessment" icon={ShieldAlert}>

        <div className="space-y-4">

          <div>
            <p className="text-slate-400 text-sm">
              Suspected Threat
            </p>

            <p className="font-semibold text-orange-400">
              {report.suspected_threat}
            </p>
          </div>

          <div>
            <p className="text-slate-400 text-sm">
              Attack Assessment
            </p>

            <p className="font-semibold">
              {report.attack_assessment.replaceAll("_", " ")}
            </p>
          </div>

          <div>
            <p className="text-slate-400 text-sm">
              Severity Reason
            </p>

            <p>{report.severity_reason}</p>
          </div>

        </div>

      </Section>


      <Section title="Observed Network Evidence" icon={Activity}>

        <div className="overflow-x-auto">

          <table className="w-full text-left">

            <thead className="bg-slate-800 text-slate-300">

              <tr>
                <th className="p-3">Feature</th>
                <th className="p-3">Observed Value</th>
                <th className="p-3">Interpretation</th>
              </tr>

            </thead>

            <tbody>

              {report.evidence.map((item, index) => (

                <tr
                  key={index}
                  className="border-b border-slate-800"
                >

                  <td className="p-3 font-medium">
                    {item.feature}
                  </td>

                  <td className="p-3 text-cyan-400">
                    {item.observed_value}
                  </td>

                  <td className="p-3">
                    {item.interpretation}
                  </td>

                </tr>

              ))}

            </tbody>

          </table>

        </div>

      </Section>


      <Section title="Device Behaviour Analysis" icon={Cpu}>
        {report.device_behavior_analysis}
      </Section>


      <Section title="Potential Impact" icon={AlertTriangle}>
        <ListItems items={report.potential_impact} />
      </Section>


      <Section title="Possible Causes" icon={Search}>
        <ListItems items={report.possible_causes} />
      </Section>


      <Section title="Recommended Mitigation" icon={ShieldCheck}>
        <ListItems items={report.recommended_actions} />
      </Section>


      <Section title="Alternative Explanations" icon={Search}>
        <ListItems items={report.alternative_explanations} />
      </Section>


      <Section title="False Positive Assessment" icon={Info}>
        {report.false_positive_assessment}
      </Section>


      <Section title="Investigation Limitations" icon={AlertTriangle}>
        <ListItems items={report.limitations} />
      </Section>


      <Section title="Knowledge Base References" icon={BookOpen}>

        <div className="space-y-3">

          {report.citations.map((citation, index) => (

            <div
              key={index}
              className="bg-slate-800 rounded-lg p-4"
            >

              <p className="text-cyan-400 font-medium">
                {citation.source}
              </p>

              <p className="text-sm text-slate-400 mt-1">
                Chunk ID: {citation.chunk_id}
              </p>

            </div>

          ))}

          {report.citations.length === 0 && (
            <p>No validated citations available.</p>
          )}

        </div>

      </Section>


      <Section title="Final Conclusion" icon={FileText}>
        {report.conclusion}
      </Section>


      <p className="text-center text-sm text-slate-500 pb-6">
        AI-generated investigation based on available network evidence.
        Analyst verification is recommended.
      </p>

    </div>
  );
}