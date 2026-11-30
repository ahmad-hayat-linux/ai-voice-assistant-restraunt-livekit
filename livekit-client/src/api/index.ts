import { STRING_API, STRING_ERRORS } from "../utils/strings";
import { MenuData, TokenResponse } from "../utils/types";

export const API_URL = (import.meta.env.VITE_API_URL ?? "").replace(/\/$/, "");

export const fetchLiveKitToken = async (): Promise<TokenResponse> => {
  if (!API_URL) {
    throw new Error(STRING_ERRORS.missingApiUrl);
  }

  const response = await fetch(`${API_URL}${STRING_API.tokenEndpoint}`, {
    method: "POST",
    headers: {
      Accept: STRING_API.acceptJson,
    },
  });

  if (!response.ok) {
    throw new Error(STRING_ERRORS.tokenFetchFailed(response.status));
  }

  const data = (await response.json()) as TokenResponse;

  if (!data.token || !data.url || !data.room) {
    throw new Error(STRING_ERRORS.invalidTokenPayload);
  }

  return data;
};

export const fetchMenu = async (): Promise<MenuData> => {
  if (!API_URL) {
    throw new Error(STRING_ERRORS.missingApiUrl);
  }

  const response = await fetch(`${API_URL}${STRING_API.menuEndpoint}`, {
    method: "GET",
    headers: {
      Accept: STRING_API.acceptJson,
    },
  });

  if (!response.ok) {
    throw new Error(STRING_ERRORS.menuFetchFailed(response.status));
  }

  return (await response.json()) as MenuData;
};
