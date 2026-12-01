import axios from "axios";

const DEFAULT_API_URL = window.location.hostname === "aegisx.test" ? "https://api.aegisx.test" : "http://127.0.0.1:8001";
const API_STORAGE_KEY = "aegis_api_endpoint";

export const getApiBaseUrl = (): string => {
    try {
        const saved = localStorage.getItem(API_STORAGE_KEY);
        return saved || DEFAULT_API_URL;
    } catch {
        return DEFAULT_API_URL;
    }
};

const api = axios.create({
    baseURL: getApiBaseUrl(),
    timeout: 10000
});

export const setApiBaseUrl = (endpoint: string): void => {
    const normalized = endpoint.trim().replace(/\/+$/, "");
    localStorage.setItem(API_STORAGE_KEY, normalized);
    api.defaults.baseURL = normalized;
};

api.interceptors.request.use((config) => {
    const token = sessionStorage.getItem("aegis_access_token");

    if (token) {
        config.headers.Authorization = `Bearer ${token}`;
    }

    return config;
});

export default api;
