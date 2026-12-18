import { apiRequest } from "./api.js";

import {
  authenticatedRequest,
} from "./authService.js";

import {
  getProducts,
} from "./productService.js";


export function getSimilarProducts(
  productId,
  limit = 4,
  signal
) {

  return apiRequest(
    `/recommendations/similar/${productId}?limit=${limit}`,
    { signal }
  );

}


export function getPersonalizedProducts(
  limit = 8,
  signal
) {

  return authenticatedRequest(
    `/recommendations/personalized?limit=${limit}`,
    { signal }
  );

}


export async function getPopularProducts(
  limit = 8,
  signal
) {

  const response = await getProducts({
    sortBy: "popular",
    limit,
    signal,
  });

  return {
    strategy: "popularity",
    count: response.items.length,
    items: response.items,
  };

}