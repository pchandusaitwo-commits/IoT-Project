import { useState } from "react";
import { Network, Search, X } from "lucide-react";

function formatBytes(bytes = 0) {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024)
    return `${(bytes / 1024).toFixed(2)} KB`;

  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
}

function formatTime(timestamp) {
  if (!timestamp) return "—";
  return new Date(timestamp).toLocaleTimeString();
}

function getStatus(device) {
  if (!device.active) return "INACTIVE";
  return device.status ?? "NOT EVALUATED";
}

function getStatusColor(status) {
  switch (status) {
    case "NORMAL":
      return "text-green-400 bg-green-500/10";

    case "INTRUSION":
      return "text-red-400 bg-red-500/10";

    case "INACTIVE":
      return "text-slate-400 bg-slate-500/10";

    default:
      return "text-yellow-400 bg-yellow-500/10";
  }
}

export default function DeviceTable({ devices = [] }) {

  const [search, setSearch] = useState("");
  const [filter, setFilter] = useState("ALL");
  const [selectedIp, setSelectedIp] = useState(null);

  const selectedDevice = devices.find(
    device => device.ip === selectedIp
  );

  const filteredDevices = devices.filter(device => {

    const query = search.toLowerCase();

    const matchesSearch = [
      device.name,
      device.ip,
      device.mac
    ].some(value =>
      (value ?? "").toLowerCase().includes(query)
    );

    const matchesFilter =
      filter === "ALL" ||
      getStatus(device) === filter;

    return matchesSearch && matchesFilter;
  });

  return (

    <div className="bg-slate-900 border border-slate-800 rounded-xl p-5">

      {/* Header */}

      <div className="flex items-center gap-3 mb-5">

        <Network className="text-cyan-400" />

        <div>
          <h2 className="text-xl font-bold">
            Network Devices
          </h2>

          <p className="text-sm text-slate-400">
            Device inventory and live traffic statistics
          </p>
        </div>

      </div>


      {/* Search and filter */}

      <div className="flex flex-wrap gap-3 mb-5">

        <div className="flex items-center gap-2 bg-slate-800 rounded-lg px-3 py-2">

          <Search size={18} className="text-slate-400" />

          <input
            type="text"
            placeholder="Search name, IP or MAC..."
            value={search}
            onChange={e => setSearch(e.target.value)}
            className="bg-transparent outline-none text-sm"
          />

        </div>

        <select
          value={filter}
          onChange={e => setFilter(e.target.value)}
          className="bg-slate-800 rounded-lg px-3 py-2 text-sm"
        >
          <option value="ALL">All devices</option>
          <option value="NORMAL">Normal</option>
          <option value="INTRUSION">Intrusion</option>
          <option value="INACTIVE">Inactive</option>
          <option value="NOT EVALUATED">
            Not evaluated
          </option>
        </select>

      </div>


      {/* Device table */}

      <div className="overflow-x-auto">

        <table className="w-full text-sm text-left">

          <thead className="text-slate-400 bg-slate-800">

            <tr>
              {[
                "Device",
                "IP Address",
                "MAC Address",
                "Status",
                "Packets Sent",
                "Packets Received",
                "Bytes Sent",
                "Bytes Received",
                "ML Score",
                "Details"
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

            {filteredDevices.map(device => {

              const status = getStatus(device);

              return (

                <tr
                  key={device.ip}
                  className="border-b border-slate-800 hover:bg-slate-800/50"
                >

                  <td className="p-3 font-medium whitespace-nowrap">
                    {device.name}
                  </td>

                  <td className="p-3 font-mono">
                    {device.ip}
                  </td>

                  <td className="p-3 font-mono text-slate-400">
                    {device.mac ?? "Unknown"}
                  </td>

                  <td className="p-3">
                    <span className={`px-2 py-1 rounded-md text-xs whitespace-nowrap ${getStatusColor(status)}`}>
                      {status}
                    </span>
                  </td>

                  <td className="p-3">
                    {device.packets_sent}
                  </td>

                  <td className="p-3">
                    {device.packets_received}
                  </td>

                  <td className="p-3 whitespace-nowrap">
                    {formatBytes(device.bytes_sent)}
                  </td>

                  <td className="p-3 whitespace-nowrap">
                    {formatBytes(device.bytes_received)}
                  </td>

                  <td className="p-3">
                    {device.active && device.probability != null
                      ? `${(device.probability * 100).toFixed(1)}%`
                      : "—"}
                  </td>

                  <td className="p-3">

                    <button
                      onClick={() => setSelectedIp(device.ip)}
                      className="text-cyan-400 hover:underline cursor-pointer"
                    >
                      View
                    </button>

                  </td>

                </tr>

              );

            })}

            {filteredDevices.length === 0 && (
              <tr>
                <td
                  colSpan={10}
                  className="p-6 text-center text-slate-400"
                >
                  No matching devices
                </td>
              </tr>
            )}

          </tbody>

        </table>

      </div>


      {/* Device details modal */}

      {selectedDevice && (

        <div className="fixed inset-0 z-50 bg-black/70 flex items-center justify-center p-4">

          <div className="bg-slate-900 border border-slate-700 rounded-xl p-6 w-full max-w-2xl max-h-[90vh] overflow-y-auto">

            <div className="flex justify-between items-center mb-5">

              <div>

                <h2 className="text-xl font-bold">
                  {selectedDevice.name}
                </h2>

                <p className="text-slate-400 text-sm">
                  Detailed device information
                </p>

              </div>

              <button
                onClick={() => setSelectedIp(null)}
                className="text-slate-400 hover:text-white cursor-pointer"
              >
                <X />
              </button>

            </div>


            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">

              {[
                ["IP Address", selectedDevice.ip],
                ["MAC Address", selectedDevice.mac ?? "Unknown"],
                ["Activity", selectedDevice.active ? "Active" : "Inactive"],
                ["Current Status", getStatus(selectedDevice)],
                ["Packets Sent", selectedDevice.packets_sent],
                ["Packets Received", selectedDevice.packets_received],
                ["Bytes Sent", formatBytes(selectedDevice.bytes_sent)],
                ["Bytes Received", formatBytes(selectedDevice.bytes_received)],
                ["Unique Destinations", selectedDevice.unique_destinations],
                ["First Seen", formatTime(selectedDevice.first_seen)],
                ["Last Seen", formatTime(selectedDevice.last_seen)],
                ["Last ML Prediction", selectedDevice.status],
                [
                  "Last Intrusion Score",
                  selectedDevice.probability != null
                    ? `${(selectedDevice.probability * 100).toFixed(2)}%`
                    : "Not evaluated"
                ]
              ].map(([label, value]) => (

                <div
                  key={label}
                  className="bg-slate-800 rounded-lg p-3"
                >

                  <p className="text-xs text-slate-400 mb-1">
                    {label}
                  </p>

                  <p className="font-medium break-all">
                    {value}
                  </p>

                </div>

              ))}

            </div>


            {/* ML features */}

            <h3 className="font-bold text-lg mt-6 mb-3">
              Last Evaluated Traffic Features
            </h3>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">

              {Object.entries(
                selectedDevice.features ?? {}
              ).map(([key, value]) => (

                <div
                  key={key}
                  className="bg-slate-800 rounded-lg p-3"
                >

                  <p className="text-xs text-slate-400 capitalize">
                    {key.replaceAll("_", " ")}
                  </p>

                  <p className="font-medium mt-1">
                    {value == null
                      ? "Unavailable"
                      : typeof value === "number"
                        ? Number(value.toFixed(2))
                        : String(value)}
                  </p>

                </div>

              ))}

            </div>

            {Object.keys(selectedDevice.features ?? {}).length === 0 && (
              <p className="text-slate-400 text-sm">
                No ML features available for this device.
              </p>
            )}

          </div>

        </div>

      )}

    </div>

  );
}