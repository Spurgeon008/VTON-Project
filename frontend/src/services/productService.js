import axios from "axios";

import API_BASE_URL from "../config/api";

const client = axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000,
});

export const getProducts = async (category) => {
  const response = await client.get("/products", {
    params: category ? { category } : {},
  });

  return response.data.data;
};

export const seedProducts = async () => {
  const response = await client.post("/products/seed");
  return response.data;
};

export const getProductById = async (productId) => {
  const response = await client.get(`/products/${productId}`);
  return response.data;
};

export const getWeatherOutfitRecommendation = async (payload) => {
  const response = await client.post("/recommendations/weather-outfit", payload);
  return response.data;
};
