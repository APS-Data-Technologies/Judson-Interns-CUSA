import axiosClient from "./axiosClient";

export async function getStudents(filters = {}) {
  const params = {};
  if (filters.university) params.university = filters.university;
  if (filters.cohort) params.cohort = filters.cohort;
  if (filters.search) params.search = filters.search;
  const response = await axiosClient.get("/api/students/", { params });
  return response.data.results;
}

export async function createStudent(data) {
  const response = await axiosClient.post("/api/students/", data);
  return response.data;
}

export async function advanceStudent(id) {
  const response = await axiosClient.patch(`/api/students/${id}/advance/`);
  return response.data;
}

export async function dropStudent(id) {
  const response = await axiosClient.patch(`/api/students/${id}/drop/`);
  return response.data;
}

export async function getStudentHistory(id) {
  const response = await axiosClient.get(`/api/students/${id}/history/`);
  return response.data;
}
