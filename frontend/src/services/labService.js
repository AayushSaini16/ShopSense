import { apiRequest } from "./api.js";


export function getLabStatistics(signal) {

  return apiRequest(
    "/lab/statistics",
    { signal }
  );

}


export function getLabProfiles(signal) {

  return apiRequest(
    "/lab/profiles",
    { signal }
  );

}


export function getLabHistory(profileId, signal) {

  return apiRequest(
    `/lab/history/${profileId}`,
    { signal }
  );

}


export function getLabRecommendations(
  profileId,
  algorithm = "hybrid",
  k = 10,
  signal
) {

  const params = new URLSearchParams({
    algorithm,
    k: String(k),
  });

  return apiRequest(
    `/lab/recommend/${profileId}?${params}`,
    { signal }
  );

}


export function compareLabModels(
  profileId,
  k = 5,
  signal
) {

  return apiRequest(
    `/lab/compare/${profileId}?k=${k}`,
    { signal }
  );

}


export function getLabEvaluation(signal) {

  return apiRequest(
    "/lab/evaluation",
    { signal }
  );

}