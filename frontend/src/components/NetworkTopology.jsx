import { useEffect, useRef, useState } from "react";

import {
  ReactFlow,
  Background,
  Controls,
  Handle,
  Position,
  MarkerType
} from "@xyflow/react";

import {
  Thermometer,
  Droplets,
  Lightbulb,
  Activity,
  Camera,
  Server,
  Network,
  ShieldAlert
} from "lucide-react";

import "@xyflow/react/dist/style.css";


const DEVICE_CONFIG = [
  {
    ip: "10.0.0.11",
    name: "Temperature Sensor",
    icon: Thermometer
  },
  {
    ip: "10.0.0.12",
    name: "Humidity Sensor",
    icon: Droplets
  },
  {
    ip: "10.0.0.13",
    name: "Smart Light",
    icon: Lightbulb
  },
  {
    ip: "10.0.0.14",
    name: "Motion Sensor",
    icon: Activity
  },
  {
    ip: "10.0.0.15",
    name: "Smart Camera",
    icon: Camera
  },
  {
    ip: "10.0.0.200",
    name: "Security Test Device",
    icon: ShieldAlert
  }
];


function DeviceNode({ data }) {

  const Icon = data.icon;

  const abnormal = data.status === "INTRUSION";

const color = !data.active
  ? "#64748b"
  : abnormal
    ? "#ef4444"
    : data.status === "NORMAL"
      ? "#22c55e"
      : "#eab308";

  return (

    <div
      className="bg-slate-900 rounded-xl p-3 w-[210px]"
      style={{ border: `1.5px solid ${color}` }}
    >

      <Handle
        type="target"
        position={Position.Left}
      />

      <div className="flex items-center gap-3">

        <Icon size={26} color={color} />

        <div>

          <div className="text-sm font-bold">
            {data.name}
          </div>

          <div className="text-xs text-slate-400">
            {data.ip}
          </div>

        </div>

      </div>

      <div
        className="text-xs mt-2"
        style={{ color }}
      >
        {data.active
            ? data.status ?? "NOT EVALUATED"
            : "INACTIVE"}
      </div>

      <div className="text-xs text-slate-400 mt-1">
        TX: {data.packets_sent ?? 0}
        {" | "}
        RX: {data.packets_received ?? 0}
      </div>

      <Handle
        type="source"
        position={Position.Right}
      />

    </div>
  );
}


function SwitchNode() {

  return (

    <div className="bg-slate-900 border border-cyan-500 rounded-xl p-5 text-center">

      <Handle
        type="target"
        position={Position.Left}
      />

      <Network
        size={36}
        className="text-cyan-400 mx-auto"
      />

      <div className="font-bold mt-2">
        Switch1
      </div>

      <div className="text-xs text-slate-400">
        Ethernet Switch
      </div>

      <Handle
        type="source"
        position={Position.Right}
      />

    </div>
  );
}


const nodeTypes = {
  device: DeviceNode,
  switch: SwitchNode
};


export default function NetworkTopology({
  devices = [],
  packets = [],
  compact = false
}) {

  const lastPacketId = useRef(null);

  const [activeLinks, setActiveLinks] = useState({});

  const devicesByIp = Object.fromEntries(
    devices.map(device => [device.ip, device])
  );


  useEffect(() => {

    if (!packets.length) {
      return;
    }

    const newestId =
      packets[packets.length - 1].packet_id;

    if (newestId == null) {
      return;
    }

    if (
      lastPacketId.current === null ||
      newestId < lastPacketId.current
    ) {
      lastPacketId.current = newestId;
      setActiveLinks({});
      return;
    }

    const newPackets = packets.filter(
      packet =>
        packet.packet_id > lastPacketId.current
    );

    lastPacketId.current = newestId;

    const links = {};

    for (const packet of newPackets) {

      const src = packet.source_ip;
      const dst = packet.destination_ip;

      if (src === "10.0.0.100") {

        links[dst] = true;
        links["broker"] = true;

      } else if (dst === "10.0.0.100") {

        links[src] = true;
        links["broker"] = true;

      }
    }

    setActiveLinks(links);

  }, [packets]);


  const nodes = DEVICE_CONFIG.map((config, index) => ({

    id: config.ip,

    type: "device",

    position: {
      x: 0,
      y: index * 100
    },

    data: {
      ...config,
      ...devicesByIp[config.ip]
    }

  }));


  nodes.push({

    id: "switch",

    type: "switch",

    position: {
      x: 315,
      y: 250
    },

    data: {}

  });


  nodes.push({

    id: "10.0.0.100",

    type: "device",

    position: {
      x: 535,
      y: 250
    },

    data: {
      name: "MQTT Broker",
      ip: "10.0.0.100",
      icon: Server,
      ...devicesByIp["10.0.0.100"]
    }

  });


  const edges = DEVICE_CONFIG.map(config => {

    const device = devicesByIp[config.ip];

    const abnormal =
        device?.active &&
        device?.status === "INTRUSION";

    const active = Boolean(activeLinks[config.ip]);

    return {

      id: `${config.ip}-switch`,

      source: config.ip,

      target: "switch",

      type: "default",

      animated: active,

      style: {
        stroke: abnormal
          ? "#ef4444"
          : active
            ? "#38bdf8"
            : "#475569",

        strokeWidth: active ? 3 : 1.5
      }

    };

  });


  edges.push({

    id: "switch-broker",

    source: "switch",

    target: "10.0.0.100",

    type: "default",

    animated: Boolean(activeLinks["broker"]),

    style: {
      stroke: activeLinks["broker"]
        ? "#38bdf8"
        : "#475569",

      strokeWidth: 3
    },

    markerEnd: {
      type: MarkerType.ArrowClosed,
      color: "#38bdf8"
    }

  });


  return (

    <div className="bg-slate-900 border border-slate-800 rounded-xl p-4">

      <div className="flex justify-between items-center mb-4">

        <div>

          <h2 className="text-lg font-semibold">
            Live Network Topology
          </h2>

          <p className="text-sm text-slate-400">
            GNS3 IoT Network · MQTT Port 1883
          </p>

        </div>

        <div className="text-sm text-cyan-400">
          Observed traffic
        </div>

      </div>

      <div style={{ height: compact ? 430 : 650, width: "100%" }}>

        <ReactFlow
          nodes={nodes}
          edges={edges}
          nodeTypes={nodeTypes}
          nodesDraggable={false}
          nodesConnectable={false}
          fitView
          colorMode="dark"
          minZoom={0.2}
        >

          <Background
            color="#334155"
            gap={20}
          />

          <Controls />

        </ReactFlow>

      </div>

      <div className="flex flex-wrap gap-5 text-xs mt-4">

        <span className="text-green-400">
          ● Normal device
        </span>

        <span className="text-cyan-400">
          ● Observed packet flow
        </span>

        <span className="text-red-400">
          ● Abnormal device
        </span>

        <span className="text-slate-400">
          ● Inactive device
        </span>

      </div>

    </div>
  );
}