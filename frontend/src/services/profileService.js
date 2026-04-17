import axios from "axios";

import API_BASE_URL from "../config/api";

const client = axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000,
});

export const getProfile = async (userId = "default-user") => {
  const response = await client.get("/profile", { params: { user_id: userId } });
  return response.data.data;
};

export const upsertProfile = async (payload) => {
  const response = await client.put("/profile", payload);
  return response.data.data;
};
