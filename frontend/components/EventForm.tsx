"use client";

import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { api } from "@/lib/api";

interface EventFormProps {
  onCreated: () => void;
}

export function EventForm({ onCreated }: EventFormProps) {
  const [expanded, setExpanded] = useState(false);
  const [type, setType] = useState("life_event");
  const [submitting, setSubmitting] = useState(false);
  const [form, setForm] = useState({
    title: "",
    category: "",
    event_date: new Date().toISOString().slice(0, 10),
    description: "",
    motivation: "",
    outcome: "",
    lessons_learned: "",
    prediction: "",
    risk_assessment: "",
  });

  const handleSubmit = async () => {
    if (!form.title.trim()) return;
    setSubmitting(true);
    try {
      await api.createEvent({
        type,
        title: form.title,
        category: form.category || null,
        event_date: form.event_date,
        description: form.description || null,
        motivation: form.motivation || null,
        outcome: form.outcome || null,
        lessons_learned: form.lessons_learned || null,
        prediction: type === "decision" ? form.prediction : null,
        risk_assessment: type === "decision" ? form.risk_assessment : null,
      });
      setForm({ title: "", category: "", event_date: new Date().toISOString().slice(0, 10), description: "", motivation: "", outcome: "", lessons_learned: "", prediction: "", risk_assessment: "" });
      setExpanded(false);
      onCreated();
    } catch (e) {
      alert("创建失败: " + (e as Error).message);
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <Card>
      <CardHeader
        className="pb-2 cursor-pointer"
        onClick={() => setExpanded(!expanded)}
      >
        <CardTitle className="text-base flex items-center justify-between">
          <span>{expanded ? "▼ 新建" : "▶ 新建事件 / 决策"}</span>
          {!expanded && <span className="text-xs text-gray-400">点击展开</span>}
        </CardTitle>
      </CardHeader>

      {expanded && (
        <CardContent className="space-y-4">
          {/* Type selector */}
          <div>
            <label className="text-sm font-medium mb-1 block">类型</label>
            <Select value={type} onValueChange={(v) => setType(v || "life_event")}>
              <SelectTrigger>
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="life_event">生活事件</SelectItem>
                <SelectItem value="decision">决策</SelectItem>
              </SelectContent>
            </Select>
          </div>

          {/* Category */}
          <div>
            <label className="text-sm font-medium mb-1 block">分类</label>
            <Select value={form.category} onValueChange={(v) => setForm({ ...form, category: v || "" })}>
              <SelectTrigger>
                <SelectValue placeholder="选择分类..." />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="career">职业</SelectItem>
                <SelectItem value="education">教育</SelectItem>
                <SelectItem value="personal">个人</SelectItem>
                <SelectItem value="health">健康</SelectItem>
                <SelectItem value="research">研究</SelectItem>
              </SelectContent>
            </Select>
          </div>

          {/* Title + Date */}
          <div className="flex gap-3">
            <div className="flex-1">
              <label className="text-sm font-medium mb-1 block">标题 *</label>
              <Input value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} placeholder="简短描述..." />
            </div>
            <div className="w-36">
              <label className="text-sm font-medium mb-1 block">日期</label>
              <Input type="date" value={form.event_date} onChange={(e) => setForm({ ...form, event_date: e.target.value })} />
            </div>
          </div>

          {/* Description */}
          <div>
            <label className="text-sm font-medium mb-1 block">详细描述</label>
            <Textarea value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} placeholder="发生了什么？..." rows={2} />
          </div>

          {/* Motivation */}
          <div>
            <label className="text-sm font-medium mb-1 block">
              {type === "decision" ? "理由：我为什么选择这个？" : "动机"}
            </label>
            <Textarea value={form.motivation} onChange={(e) => setForm({ ...form, motivation: e.target.value })} placeholder={type === "decision" ? "我的考量是什么..." : "为什么做这件事..."} rows={2} />
          </div>

          {/* Decision-specific fields */}
          {type === "decision" && (
            <>
              <div className="bg-blue-50 p-3 rounded-lg space-y-3">
                <h4 className="text-sm font-semibold text-blue-800">决策详情</h4>
                <div>
                  <label className="text-sm font-medium mb-1 block">预测：我预期会发生什么？*</label>
                  <Textarea value={form.prediction} onChange={(e) => setForm({ ...form, prediction: e.target.value })} placeholder="如果选A，我觉得会..." rows={2} />
                </div>
                <div>
                  <label className="text-sm font-medium mb-1 block">风险：可能会出什么问题？</label>
                  <Textarea value={form.risk_assessment} onChange={(e) => setForm({ ...form, risk_assessment: e.target.value })} placeholder="最大的不确定因素是..." rows={2} />
                </div>
              </div>
            </>
          )}

          {/* Outcome + Lessons for life events */}
          {type === "life_event" && (
            <>
              <div>
                <label className="text-sm font-medium mb-1 block">结果</label>
                <Textarea value={form.outcome} onChange={(e) => setForm({ ...form, outcome: e.target.value })} placeholder="结果如何..." rows={2} />
              </div>
              <div>
                <label className="text-sm font-medium mb-1 block">教训</label>
                <Textarea value={form.lessons_learned} onChange={(e) => setForm({ ...form, lessons_learned: e.target.value })} placeholder="学到了什么..." rows={2} />
              </div>
            </>
          )}

          <div className="flex gap-2">
            <Button onClick={handleSubmit} disabled={submitting || !form.title.trim()}>
              {submitting ? "保存中..." : "保存"}
            </Button>
            <Button variant="outline" onClick={() => setExpanded(false)}>
              取消
            </Button>
          </div>
        </CardContent>
      )}
    </Card>
  );
}
