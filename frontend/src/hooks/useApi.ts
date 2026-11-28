import { useCallback, useEffect, useRef, useState } from "react";
import { api } from "../services/api";
export function useApi<T = any>(path: string) {
  const [data, setData] = useState<T | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);
  const request = useRef(0);
  const reload = useCallback(async () => {
    const current = ++request.current;
    try {
      const result = await api<T>(path);
      if (current === request.current) {
        setData(result);
        setError("");
      }
    } catch (e) {
      if (current === request.current) setError((e as Error).message);
    } finally {
      if (current === request.current) setLoading(false);
    }
  }, [path]);
  useEffect(() => {
    setData(null);
    setLoading(true);
    void reload();
    return () => {
      request.current++;
    };
  }, [reload]);
  return { data, error, loading, reload, setData };
}
