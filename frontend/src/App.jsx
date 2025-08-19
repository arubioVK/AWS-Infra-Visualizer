/*
import React from "react";
import GraphView from "./components/GraphView";

function App() {
  return (
    <div style={{ padding: "20px", fontFamily: "Arial, sans-serif" }}>
      <header style={{ marginBottom: "20px" }}>
        <h1 style={{ color: "#007ACC" }}>AWS Infra Visualizer</h1>
        <p>Visualiza tu infraestructura de AWS de forma interactiva</p>
      </header>

      <main>
        <GraphView />
      </main>
    </div>
  );
}

export default App;
*/
import React, { useState, useRef } from "react";
import GraphView from "./components/GraphView";
import api from "./api";

function App() {
  const [loading, setLoading] = useState(false);
  const [graphKey, setGraphKey] = useState(0); // Para forzar re-render de GraphView
  const accessKeyRef = useRef();
  const secretKeyRef = useRef();
  const regionRef = useRef();

  const handleScan = async (e) => {
    e.preventDefault(); // evita recargar la página
    const accessKey = accessKeyRef.current.value;
    const secretKey = secretKeyRef.current.value;
    const region = regionRef.current.value;

    if (!accessKey || !secretKey || !region) {
      alert("Rellena todos los campos");
      return;
    }

    try {
      setLoading(true);
      await api.post("/scan/", {
        aws_access_key: accessKey,
        aws_secret_key: secretKey,
        region,
      });
      alert("Scan completado. Actualizando grafo...");
      setGraphKey((prev) => prev + 1); // fuerza re-render de GraphView
    } catch (error) {
      console.error(error);
      alert("Error al realizar el scan. Revisa la consola.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ padding: "20px", fontFamily: "Arial, sans-serif" }}>
      <header style={{ marginBottom: "20px" }}>
        <h1 style={{ color: "#007ACC" }}>AWS Infra Visualizer</h1>
        <p>Visualiza tu infraestructura de AWS de forma interactiva</p>
      </header>

      <form onSubmit={handleScan} style={{ marginBottom: "20px" }}>
        <input
          ref={accessKeyRef}
          type="text"
          placeholder="AWS Access Key"
          style={{ marginRight: "10px", padding: "5px" }}
        />
        <input
          ref={secretKeyRef}
          type="password"
          placeholder="AWS Secret Key"
          style={{ marginRight: "10px", padding: "5px" }}
        />
        <input
          ref={regionRef}
          type="text"
          placeholder="Región (ej. us-east-1)"
          style={{ marginRight: "10px", padding: "5px" }}
        />
        <button
          type="submit"
          disabled={loading}
          style={{
            padding: "5px 15px",
            backgroundColor: "#007ACC",
            color: "white",
            border: "none",
            borderRadius: "5px",
            cursor: "pointer",
          }}
        >
          {loading ? "Escaneando..." : "Lanzar Scan AWS"}
        </button>
      </form>

      <main>
        {/* Cada vez que graphKey cambia, GraphView se re-renderiza */}
        <GraphView key={graphKey} />
      </main>
    </div>
  );
}

export default App;
