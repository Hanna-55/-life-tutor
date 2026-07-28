"use client";

import { useEffect, useState } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";
import { Badge } from "@/components/ui/badge";
import { Input } from "@/components/ui/input";
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { api } from "@/lib/api";
import type { Event, DecisionAnalysis } from "@/lib/types";

interface DecisionLogProps {
  refreshKey: number;
}

export function DecisionLog({ refreshKey }: DecisionLogProps) {
  const [decisions, setDecisions] = useState<Event[]>([]);
  const [analysis, setAnalysis] = useState<DecisionAnalysis | null>(null);
  const [loading, setLoading] = useState(true);
  const [analyzing, setAnalyzing] = useState(false);
  const [reviewId, setReviewId] = useState<string | null>(null);
  const [actualResult, setActualResult] = useState("");
  const [accuracy, setAccuracy] = useState<number | null>(null);
  const [submitting, setSubmitting] = useState(false);

  const fetchData = async () => {
    setLoading(true);
    try {
      const data = await api.listEvents({ type: "decision", limit: "50" });
      setDecisions(data.items || []);
    } catch { /* noop */ }
    setLoading(false);
  };

  useEffect(() => {
    fetchData();
    // Auto-load analysis if there are decisions
    loadAnalysis();
  }, [refreshKey]);

  const loadAnalysis = async () => {
    try {
      const result = await api.analyzeDecisions();
      setAnalysis(result);
    } catch { /* noop */ }
  };

  const handleAnalyze = async () => {
    setAnalyzing(true);
    await loadAnalysis();
    setAnalyzing(false);
  };

  const handleReview = async () => {
    if (!reviewId || !actualResult.trim()) return;
    setSubmitting(true);
    try {
      await api.reviewDecision(reviewId, {
        actual_result: actualResult,
        prediction_accuracy: accuracy,
      });
      setReviewId(null);
      setActualResult("");
      setAccuracy(null);
      fetchData();
      loadAnalysis();
    } catch {
      alert("回顾失败");
    } finally {
      setSubmitting(false);
    }
  };

  const pendingReview = decisions.filter((d) => !d.actual_result);
  const reviewed = decisions.filter((d) => d.actual_result);

  return (
    <div className="space-y-4">
      {/* AI Analysis */}
      <Card className="border-blue-300 bg-blue-50/50">
        <CardHeader className="pb-2">
          <CardTitle className="text-base flex items-center justify-between">
            <span>AI 决策分析</span>
            <Button size="sm" variant="outline" onClick={handleAnalyze} disabled={analyzing}>
              {analyzing ? "分析中..." : "刷新分析"}
            </Button>
          </CardTitle>
        </CardHeader>
        <CardContent>
          {!analysis || (!analysis.summary && !analysis.prediction_accuracy) ? (
            <p className="text-sm text-gray-500">
              {decisions.length === 0
                ? "还没有决策记录。创建一些决策后点击「刷新分析」。"
                : "点击上方按钮生成 AI 分析。"}
            </p>
          ) : (
            <div className="space-y-3 text-sm">
              {analysis.prediction_accuracy && (
                <div>
                  <h4 className="font-semibold text-blue-800">预测准确性</h4>
                  <p className="text-gray-700">{analysis.prediction_accuracy}</p>
                </div>
              )}
              {analysis.decision_patterns && (
                <div>
                  <h4 className="font-semibold text-blue-800">常见决策模式</h4>
                  <p className="text-gray-700">{analysis.decision_patterns}</p>
                </div>
              )}
              {analysis.recurring_errors && (
                <div>
                  <h4 className="font-semibold text-red-700">重复性错误</h4>
                  <p className="text-gray-700">{analysis.recurring_errors}</p>
                </div>
              )}
              {analysis.success_strategies && (
                <div>
                  <h4 className="font-semibold text-green-700">成功策略</h4>
                  <p className="text-gray-700">{analysis.success_strategies}</p>
                </div>
              )}
            </div>
          )}
        </CardContent>
      </Card>

      {loading ? (
        <div className="text-gray-500 text-center py-8">加载中...</div>
      ) : (
        <>
          {/* Pending reviews */}
          {pendingReview.length > 0 && (
            <div>
              <h3 className="text-sm font-semibold text-orange-600 mb-2">
                待回顾 ({pendingReview.length})
              </h3>
              <div className="space-y-2">
                {pendingReview.map((d) => (
                  <Card key={d.id} className="border-orange-200">
                    <CardHeader className="pb-1">
                      <CardTitle className="text-base">{d.title}</CardTitle>
                      <span className="text-xs text-gray-500">{d.event_date}</span>
                    </CardHeader>
                    <CardContent>
                      {d.motivation && (
                        <p className="text-sm mb-1">
                          <span className="font-medium">理由：</span>{d.motivation}
                        </p>
                      )}
                      {d.prediction && (
                        <p className="text-sm mb-1">
                          <span className="font-medium">预测：</span>{d.prediction}
                        </p>
                      )}
                      {d.risk_assessment && (
                        <p className="text-sm mb-2 text-orange-600">
                          <span className="font-medium">风险：</span>{d.risk_assessment}
                        </p>
                      )}
                      <Button size="sm" variant="outline" onClick={() => setReviewId(d.id)}>
                        填写实际结果
                      </Button>
                    </CardContent>
                  </Card>
                ))}
              </div>
            </div>
          )}

          {/* Reviewed */}
          {reviewed.length > 0 && (
            <div>
              <h3 className="text-sm font-semibold text-green-600 mb-2">
                已回顾 ({reviewed.length})
              </h3>
              <div className="space-y-2">
                {reviewed.map((d) => (
                  <Card key={d.id}>
                    <CardHeader className="pb-1">
                      <CardTitle className="text-base">{d.title}</CardTitle>
                      <span className="text-xs text-gray-500">{d.event_date}</span>
                    </CardHeader>
                    <CardContent>
                      {d.prediction && (
                        <p className="text-sm">
                          <span className="font-medium">预测：</span>{d.prediction}
                        </p>
                      )}
                      <p className="text-sm text-green-700 mt-1">
                        <span className="font-medium">实际：</span>{d.actual_result}
                      </p>
                      {d.risk_assessment && (
                        <p className="text-sm text-orange-600 mt-1">
                          <span className="font-medium">风险：</span>{d.risk_assessment}
                        </p>
                      )}
                      {d.prediction_accuracy != null && (
                        <Badge className="mt-1" variant="outline">
                          准确率: {(d.prediction_accuracy * 100).toFixed(0)}%
                        </Badge>
                      )}
                    </CardContent>
                  </Card>
                ))}
              </div>
            </div>
          )}

          {decisions.length === 0 && (
            <div className="text-gray-500 text-center py-8">
              还没有决策记录。在「时间线」Tab 点击新建，类型选「决策」。
            </div>
          )}
        </>
      )}

      {/* Review Dialog */}
      <Dialog open={!!reviewId} onOpenChange={() => setReviewId(null)}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>未来回顾：我的预测正确吗？</DialogTitle>
          </DialogHeader>
          <div className="space-y-4">
            <div>
              <label className="text-sm font-medium mb-1 block">
                实际结果 *
              </label>
              <Textarea
                value={actualResult}
                onChange={(e) => setActualResult(e.target.value)}
                placeholder="实际发生了什么？"
                rows={3}
              />
            </div>
            <div>
              <label className="text-sm font-medium mb-1 block">
                预测准确率 (0-1)
              </label>
              <Input
                type="number"
                min={0}
                max={1}
                step={0.1}
                value={accuracy ?? ""}
                onChange={(e) =>
                  setAccuracy(e.target.value ? Number(e.target.value) : null)
                }
                placeholder="0.8"
              />
            </div>
            <div className="flex gap-2">
              <Button onClick={handleReview} disabled={submitting || !actualResult.trim()}>
                {submitting ? "提交中..." : "提交回顾"}
              </Button>
              <Button variant="outline" onClick={() => setReviewId(null)}>
                取消
              </Button>
            </div>
          </div>
        </DialogContent>
      </Dialog>
    </div>
  );
}
