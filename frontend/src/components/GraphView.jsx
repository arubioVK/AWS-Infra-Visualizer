import React, { useEffect, useRef } from "react";
import cytoscape from "cytoscape";
import api from "../api";

const GraphView = () => {
  const cyRef = useRef(null);

  useEffect(() => {
    api.get("/graph/").then((res) => {
      const { nodes, edges } = res.data;

      const cy = cytoscape({
        container: cyRef.current,
        elements: [
          ...nodes.map((n) => ({
            data: { id: n.aws_id, label: n.name || n.type, type: n.type },
          })),
          ...edges.map((e) => ({
            data: { source: e.source, target: e.target, label: e.relation_type },
          })),
        ],
        style: [
          {
            selector: "node",
            style: {
              "background-color": "#007ACC",
              label: "data(label)",
              "font-size": "10px",
              "text-valign": "center",
              "text-halign": "center",
            },
          },
          {
            selector: "edge",
            style: {
              width: 2,
              "line-color": "#ccc",
              "target-arrow-color": "#ccc",
              "target-arrow-shape": "triangle",
              "curve-style": "bezier",
              label: "data(label)",
              "font-size": "8px",
            },
          },
        ],
        layout: { name: "cose" },
      });

      cy.fit(); // ajustar al contenedor
    });
  }, []);

  return <div ref={cyRef} style={{ width: "100%", height: "600px" }} />;
};

export default GraphView;
