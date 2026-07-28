"use client";

import { useEffect, useState } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { api } from "@/lib/api";
import type { Insight, LongTermMemory } from "@/lib/types";

export function InsightPanel() {
  const [insights, setInsights] = useState<Insight[]>([]);
  const [memories, setMemories] = useState<LongTermMemory[]>([]);
  const [summary, setSummary] = useState<string>("");
  const [loading, setLoading] = useState(true);
  const [generating, setGenerating] = useState(false);

  const fetchData = async () => {
    setLoading(true);
    try {
      const [insightData, memoryData, summaryData] = await Promise.all([
        api.listInsights(),
        api.listLongTerm({ limit: "20" }),
        api.getSummary(7).catch(() => ({ summary: "" })),
      ]);
      setInsights(insightData || []);
      setMemories(memoryData || []);
      setSummary(summaryData.summary || "");
    } catch (e) {
      console.error("Failed to fetch insights:", e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  const handleGenerate = async () => {
    setGenerating(true);
    try {
      await api.generateInsights(90);
      fetchData();
    } catch (e) {
      alert("洞察生成失败: " + (e as Error).message);
    } finally {
      setGenerating(false);
    }
  };

  const categoryLabels: Record<string, string> = {
    value: "价值观",
    career_preference: "职业偏好",
    behavior_pattern: "行为模式",
    skill: "技能",
    interest: "兴趣",
    lesson: "教训",
  };

  if (loading) {
    return <div className="text-gray-500 text-center py-8">加载中...</div>;
  }

  return (
    <div className="space-y-4">
      {/* Summary */}
      {summary && (
        <Card className="bg-blue-50 border-blue-200">
          <CardHeader className="pb-2">
            <CardTitle className="text-base">近期回顾</CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-sm text-gray-700">{summary}</p>
          </CardContent>
        </Card>
      )}

      {/* Long-term memories summary */}
      {memories.length > 0 && (
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-base">
              长期记忆 ({memories.length})
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="flex flex-wrap gap-2">
              {memories.slice(0, 10).map((m) => (
                <Badge
                  key={m.id}
                  variant={m.evidence_type === "explicit" ? "default" : "secondary"}
                  className="text-xs"
                >
                  [{categoryLabels[m.category] || m.category}] {m.content}
                </Badge>
              ))}
            </div>
          </CardContent>
        </Card>
      )}

      {/* Generate insights button */}
      <div className="flex gap-2">
        <Button
          onClick={handleGenerate}
          disabled={generating}
          variant="outline"
          className="w-full"
        >
          {generating ? "生成中..." : "生成洞察报告"}
        </Button>
      </div>

      {/* Insights */}
      {insights.map((insight) => (
        <Card key={insight.id}>
          <CardHeader className="pb-2">
            <CardTitle className="text-base">{insight.title}</CardTitle>
            {insight.period_start && (
              <span className="text-xs text-gray-500">
                {insight.period_start} ~ {insight.period_end}
              </span>
            )}
          </CardHeader>
          <CardContent>
            <div className="text-sm whitespace-pre-wrap text-gray-700">
              {insight.content}
            </div>
          </CardContent>
        </Card>
      ))}

      {insights.length === 0 && !summary && memories.length === 0 && (
        <div className="text-gray-500 text-center py-8">
          还没有洞察数据。创建一些事件后可以生成洞察报告。
        </div>
      )}
    </div>
  );
}
