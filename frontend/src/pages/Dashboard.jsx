import React from "react";
import GraphView from "../components/GraphView";

const Dashboard = () => {
  return (
    <div style={{ padding: "20px" }}>
      <h1>AWS Infra Visualizer</h1>
      <GraphView />
    </div>
  );
};

export default Dashboard;
