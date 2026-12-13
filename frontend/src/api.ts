import axios from "axios";

const api = axios.create({ baseURL: "/api" });

export async function register(login: string, password: string) {
  const res = await api.post("/register", { login, password });
  return res.data;
}

export async function login(login: string, password: string) {
  const res = await api.post("/login", { login, password });
  localStorage.setItem("token", res.data.access_token);
  return res.data;
}

export async function fetchMe() {
  const token = localStorage.getItem("token");
  const res = await api.get("/me", { headers: { Authorization: `Bearer ${token}` } });
  return res.data;
}

export async function fetchPosts() {
  const token = localStorage.getItem("token");
  const res = await api.get("/posts", { headers: { Authorization: `Bearer ${token}` } });
  return res.data;
}

export async function editPost(id: number, title: string, content: string) {
  const token = localStorage.getItem("token");
  const res = await api.put(`/posts/${id}`, { title, content }, { headers: { Authorization: `Bearer ${token}` } });
  return res.data;
}

export async function deletePost(id: number) {
  const token = localStorage.getItem("token");
  const res = await api.delete(`/posts/${id}`, { headers: { Authorization: `Bearer ${token}` } });
  return res.data;
}