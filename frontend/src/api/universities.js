import axiosClient from "./axiosClient";

export async function getUniversities() {
  const response = await axiosClient.get("/api/universities/");
  return response.data.results;
}

export async function createUniversity(data) {
  const response = await axiosClient.post("/api/universities/", data);
  return response.data;
}

export async function updateUniversity(id, data) {
  const response = await axiosClient.patch(`/api/universities/${id}/`, data);
  return response.data;
}

export async function getCohorts() {
  const response = await axiosClient.get("/api/cohorts/");
  return response.data.results;
}

export async function createCohort(data) {
  const response = await axiosClient.post("/api/cohorts/", data);
  return response.data;
}
