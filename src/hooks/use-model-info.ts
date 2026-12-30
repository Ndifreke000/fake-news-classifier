import { useQuery } from "@tanstack/react-query";
import { misinformationAPI } from "@/lib/api/misinformation";

export const useModelInfo = () =>
  useQuery({ queryKey: ["model-info"], queryFn: misinformationAPI.modelInfo, staleTime: Infinity, retry: 1 });

export const percent = (value: number) => `${(value * 100).toFixed(1)}%`;
