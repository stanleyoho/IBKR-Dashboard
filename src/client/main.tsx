import { createApp } from "./App";
import "./styles.css";

const existingRoot = document.querySelector<HTMLDivElement>("#app");
const root = existingRoot ?? document.body.appendChild(document.createElement("div"));

root.id = "app";
root.replaceChildren(createApp());
