import { apiRequest } from "./api";


export function getProducts({
  search = "",
  category = "",
  minPrice,
  maxPrice,
  minRating = 0,
  minDiscount = 0,
  sortBy = "default",
  limit = 12,
  offset = 0,
  signal,
} = {}) {

  const params = new URLSearchParams();

  if (search.trim()) {
    params.set("q", search.trim());
  }

  if (category && category !== "All") {
    params.set("category", category);
  }

  if (
    minPrice !== undefined &&
    minPrice !== null &&
    minPrice !== ""
  ) {
    params.set("min_price", String(minPrice));
  }

  if (
    maxPrice !== undefined &&
    maxPrice !== null &&
    maxPrice !== ""
  ) {
    params.set("max_price", String(maxPrice));
  }

  if (minRating > 0) {
    params.set("min_rating", String(minRating));
  }

  if (minDiscount > 0) {
    params.set("min_discount", String(minDiscount));
  }

  params.set("sort_by", sortBy);

  params.set("limit", String(limit));

  params.set("offset", String(offset));

  return apiRequest(
    `/products?${params.toString()}`,
    { signal }
  );
}


export function getProductById(
  productId,
  signal
) {

  return apiRequest(
    `/products/${encodeURIComponent(productId)}`,
    { signal }
  );
}


export function createProduct(product) {

  return apiRequest("/products", {
    method: "POST",
    body: JSON.stringify(product),
  });
}


export function replaceProduct(
  productId,
  product
) {

  return apiRequest(
    `/products/${encodeURIComponent(productId)}`,
    {
      method: "PUT",
      body: JSON.stringify(product),
    }
  );
}


export function updateProduct(
  productId,
  updates
) {

  return apiRequest(
    `/products/${encodeURIComponent(productId)}`,
    {
      method: "PATCH",
      body: JSON.stringify(updates),
    }
  );
}


export function deleteProduct(productId) {

  return apiRequest(
    `/products/${encodeURIComponent(productId)}`,
    {
      method: "DELETE",
    }
  );
}

export function getProductsByIds(
  productIds,
  signal
) {

  if (!productIds.length) {

    return Promise.resolve([]);

  }

  const params = new URLSearchParams();

  productIds.forEach((id) => {

    params.append("ids", String(id));

  });

  return apiRequest(
    `/products/batch?${params.toString()}`,
    { signal }
  );

}