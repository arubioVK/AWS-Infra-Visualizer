import React, { useEffect, useRef } from "react";
import cytoscape from "cytoscape";
import api from "../api";

const GraphView = () => {
  const cyRef = useRef(null);

  useEffect(() => {
    // Obtener datos del backend
    api.get("/graph/")
      .then((res) => {
        const { nodes, edges } = res.data;

        // Inicializar Cytoscape
        cyRef.current = cytoscape({
          container: document.getElementById("cy"),
          elements: [
            ...nodes.map((node) => ({
              data: { id: node.id, label: node.label, type: node.type },
            })),
            ...edges.map((edge) => ({
              data: { source: edge.source, target: edge.target },
            })),
          ],
          style: [
            {
              selector: "node",
              style: {
                label: "data(label)",
                "text-valign": "center",
                "text-halign": "center",
                "background-color": (ele) => {
                  switch (ele.data("type")) {
                    case "S3": return "#FF9900";
                    case "EC2": return "#00AAFF";
                    case "RDS": return "#66CC66";
                    default: return "#888888";
                  }
                },
                color: "#fff",
                "font-size": 12,
                width: 50,
                height: 50,
              },
            },
            {
              selector: "edge",
              style: {
                width: 3,
                "line-color": "#999",
                "target-arrow-color": "#999",
                "target-arrow-shape": "triangle",
                "curve-style": "bezier",
              },
            },
          ],
          layout: { name: "cose", animate: true },
        });

        // Permitir arrastrar nodos
        cyRef.current.nodes().forEach((node) => node.grabify());
      })
      .catch((err) => {
        console.error("Error cargando el grafo:", err);
      });
  }, []);

  return <div id="cy" style={{ width: "100%", height: "600px", border: "1px solid #ccc", borderRadius: "8px" }} />;
};

export default GraphView;
