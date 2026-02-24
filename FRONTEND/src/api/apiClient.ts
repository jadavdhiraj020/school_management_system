import axios, { AxiosError } from "axios";
import { toast } from "sonner";

// ==========================================
// CENTRALIZED API CLIENT CONFIGURATION
// Base URL points to standard DRF endpoint
// ==========================================
export const API_BASE_URL = "http://127.0.0.1:8000/api";

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    "Content-Type": "application/json",
  },
});

// Configure Request Interceptors
apiClient.interceptors.request.use(
  (config) => {
    // Automatically attach JWT from localStorage if present
    const token = localStorage.getItem("accessToken");
    if (token && config.headers) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Configure Response Interceptors
apiClient.interceptors.response.use(
  (response) => {
    // DRF responses hit this block if 2xx
    return response;
  },
  async (error: AxiosError) => {
    const originalRequest = error.config;

    // Safety check ensuring we only retry once
    if (originalRequest && error.response?.status === 401 && !(originalRequest as any)._retry) {
      (originalRequest as any)._retry = true;

      try {
        const refreshToken = localStorage.getItem("refreshToken");
        if (!refreshToken) {
          throw new Error("No refresh token available");
        }

        // Attempt token refresh via Django path
        const response = await axios.post(`${API_BASE_URL}/auth/refresh/`, {
          refresh: refreshToken,
        });

        const newAccessToken = response.data.access;
        localStorage.setItem("accessToken", newAccessToken);

        // Update Authorization header on original request and retry
        if (originalRequest.headers) {
          originalRequest.headers.Authorization = `Bearer ${newAccessToken}`;
        }
        return apiClient(originalRequest);

      } catch (refreshError) {
        // If refresh fails, wipe local storage and force user to log in again
        localStorage.removeItem("accessToken");
        localStorage.removeItem("refreshToken");
        localStorage.removeItem("userRole");
        window.location.href = "/login";
        return Promise.reject(refreshError);
      }
    }

    // Globally handle 403 Forbidden errors gracefully
    if (error.response?.status === 403) {
      console.warn("API Error 403: Role lacks permission to access this resource.");
      toast.error("Permission Denied", {
        description: "You do not have the required role to perform this action.",
      });
    }

    return Promise.reject(error);
  }
);

export default apiClient;
