import { useState } from "react";
import { Radio, Search, Pause, Play } from "lucide-react";

export default function PacketTable({ packets = [] }) {

  const [search, setSearch] = useState("");
  const [protocol, setProtocol] = useState("ALL");
  const [paused, setPaused] = useState(false);
  const [frozenPackets, setFrozenPackets] = useState([]);

  const displayedPackets = paused
    ? frozenPackets
    : packets;

  function togglePause() {

    if (!paused) {
      setFrozenPackets([...packets]);
    }

    setPaused(!paused);
  }

  const protocols = [
    ...new Set(displayedPackets.map(p => p.protocol))
  ];

  const filteredPackets = displayedPackets
    .filter(packet => {

      const query = search.toLowerCase();

      const matchesSearch = [
        packet.source_ip,
        packet.destination_ip,
        packet.source_mac,
        packet.destination_mac
      ].some(value =>
        (value ?? "").toLowerCase().includes(query)
      );

      const matchesProtocol =
        protocol === "ALL" ||
        packet.protocol === protocol;

      return matchesSearch && matchesProtocol;

    })
    .reverse();

  return (

    <div className="bg-slate-900 border border-slate-800 rounded-xl p-5">

      {/* Header */}

      <div className="flex flex-wrap justify-between items-center gap-3 mb-5">

        <div className="flex items-center gap-3">

          <Radio className="text-cyan-400" />

          <div>

            <h2 className="text-xl font-bold">
              Live Packet Inspection
            </h2>

            <p className="text-sm text-slate-400">
              Network packets captured from GNS3
            </p>

          </div>

        </div>

        <div className={`text-sm ${
          paused ? "text-yellow-400" : "text-green-400"
        }`}>
          {paused ? "● Display Paused" : "● Live View"}
        </div>

      </div>


      {/* Controls */}

      <div className="flex flex-wrap gap-3 mb-5">

        <div className="flex items-center gap-2 bg-slate-800 rounded-lg px-3 py-2">

          <Search size={18} className="text-slate-400" />

          <input
            type="text"
            placeholder="Search IP or MAC address..."
            value={search}
            onChange={e => setSearch(e.target.value)}
            className="bg-transparent outline-none text-sm"
          />

        </div>

        <select
          value={protocol}
          onChange={e => setProtocol(e.target.value)}
          className="bg-slate-800 rounded-lg px-3 py-2 text-sm"
        >

          <option value="ALL">
            All protocols
          </option>

          {protocols.map(item => (

            <option key={item} value={item}>
              {item}
            </option>

          ))}

        </select>

        <button
          onClick={togglePause}
          className="flex items-center gap-2 bg-slate-800 hover:bg-slate-700 rounded-lg px-4 py-2 text-sm cursor-pointer"
        >

          {paused
            ? <Play size={16} />
            : <Pause size={16} />}

          {paused ? "Resume" : "Pause"}

        </button>

      </div>


      {/* Packet Table */}

      <div className="overflow-auto max-h-[450px]">

        <table className="w-full text-sm text-left">

          <thead className="sticky top-0 bg-slate-800 text-slate-400">

            <tr>

              {[
                "Packet ID",
                "Timestamp",
                "Source IP",
                "Destination IP",
                "Source MAC",
                "Destination MAC",
                "Protocol",
                "Size"
              ].map(heading => (

                <th
                  key={heading}
                  className="p-3 whitespace-nowrap"
                >
                  {heading}
                </th>

              ))}

            </tr>

          </thead>

          <tbody>

            {filteredPackets.map(packet => (

              <tr
                key={packet.packet_id}
                className="border-b border-slate-800 hover:bg-slate-800/50"
              >

                <td className="p-3 text-slate-400">
                  #{packet.packet_id}
                </td>

                <td className="p-3 whitespace-nowrap">

                  {new Date(packet.timestamp)
                    .toLocaleTimeString("en-GB", {
                      hour: "2-digit",
                      minute: "2-digit",
                      second: "2-digit",
                      fractionalSecondDigits: 3
                    })}

                </td>

                <td className="p-3 font-mono text-cyan-400">
                  {packet.source_ip}
                </td>

                <td className="p-3 font-mono text-purple-400">
                  {packet.destination_ip}
                </td>

                <td className="p-3 font-mono text-xs text-slate-400">
                  {packet.source_mac ?? "Unknown"}
                </td>

                <td className="p-3 font-mono text-xs text-slate-400">
                  {packet.destination_mac ?? "Unknown"}
                </td>

                <td className="p-3">

                  <span className="bg-blue-500/10 text-blue-400 px-2 py-1 rounded text-xs whitespace-nowrap">

                    {packet.protocol}

                  </span>

                </td>

                <td className="p-3 whitespace-nowrap">
                  {packet.packet_size} B
                </td>

              </tr>

            ))}

            {filteredPackets.length === 0 && (

              <tr>

                <td
                  colSpan={8}
                  className="p-8 text-center text-slate-400"
                >
                  No matching packets
                </td>

              </tr>

            )}

          </tbody>

        </table>

      </div>


      {/* Footer */}

      <div className="flex justify-between mt-4 text-xs text-slate-400">

        <span>
          Showing {filteredPackets.length} of {displayedPackets.length} packets
        </span>

        <span>
          Newest packets first
        </span>

      </div>

    </div>

  );
}