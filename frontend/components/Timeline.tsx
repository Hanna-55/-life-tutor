"use client";

import { useEffect, useState } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { api } from "@/lib/api";
import type { Event } from "@/lib/types";

interface TimelineProps {
  refreshKey: number;
}

const categoryLabels: Record<string, string> = {
  education: "教育",
  career: "职业",
  research: "研究",
  personal: "个人",
  health: "健康",
};

export function Timeline({ refreshKey }: TimelineProps) {
  const [events, setEvents] = useState<Event[]>([]);
  const [loading, setLoading] = useState(true);

  const fetchEvents = async () => {
    setLoading(true);
    try {
      const data = await api.listEvents({ limit: "50" });
      setEvents(data.items || []);
    } catch (e) {
      console.error("Failed to fetch events:", e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchEvents();
  }, [refreshKey]);

  if (loading) {
    return <div className="text-gray-500 text-center py-8">加载中...</div>;
  }

  if (events.length === 0) {
    return (
      <div className="text-gray-500 text-center py-8">
        还没有事件记录。点击上方按钮创建第一个。
      </div>
    );
  }

  return (
    <div className="space-y-3">
      {events.map((event) => (
        <Card key={event.id} className="hover:shadow-md transition-shadow">
          <CardHeader className="pb-2">
            <div className="flex items-start justify-between">
              <div>
                <div className="flex items-center gap-2 mb-1">
                  <Badge variant={event.type === "decision" ? "default" : "secondary"}>
                    {event.type === "decision" ? "决策" : "事件"}
                  </Badge>
                  {event.category && (
                    <Badge variant="outline">
                      {categoryLabels[event.category] || event.category}
                    </Badge>
                  )}
                </div>
                <CardTitle className="text-lg">{event.title}</CardTitle>
              </div>
              <span className="text-sm text-gray-500 whitespace-nowrap">
                {event.event_date}
              </span>
            </div>
          </CardHeader>
          <CardContent>
            {event.description && (
              <p className="text-sm text-gray-600 mb-2">{event.description}</p>
            )}
            {event.outcome && (
              <p className="text-sm">
                <span className="font-medium">结果：</span>
                {event.outcome}
              </p>
            )}
            {event.lessons_learned && (
              <p className="text-sm text-gray-600 mt-1">
                <span className="font-medium">教训：</span>
                {event.lessons_learned}
              </p>
            )}
            {event.type === "decision" && event.prediction && (
              <div className="mt-2 p-2 bg-blue-50 rounded text-sm">
                <span className="font-medium">预测：</span>
                {event.prediction}
                {event.actual_result && (
                  <>
                    <br />
                    <span className="font-medium text-green-700">实际结果：</span>
                    <span className="text-green-700">{event.actual_result}</span>
                    {event.prediction_accuracy != null && (
                      <span className="text-green-700">
                        {" "}
                        (准确率: {(event.prediction_accuracy * 100).toFixed(0)}%)
                      </span>
                    )}
                  </>
                )}
              </div>
            )}
          </CardContent>
        </Card>
      ))}
    </div>
  );
}
