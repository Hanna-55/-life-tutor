"use client";

import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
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
  const [open, setOpen] = useState(false);
  const [type, setType] = useState("life_event");
  const [loading, setLoading] = useState(false);
  const [form, setForm] = useState({
    title: "",
    description: "",
    category: "",
    event_date: new Date().toISOString().split("T")[0],
    motivation: "",
    outcome: "",
    lessons_learned: "",
    prediction: "",
    risk_assessment: "",
    importance: 3,
  });

  const handleSubmit = async () => {
    if (!form.title.trim()) return;
    setLoading(true);
    try {
      await api.createEvent({
        type,
        title: form.title,
        description: form.description || undefined,
        category: form.category || undefined,
        event_date: form.event_date,
        motivation: form.motivation || undefined,
        outcome: form.outcome || undefined,
        lessons_learned: form.lessons_learned || undefined,
        prediction: type === "decision" ? form.prediction : undefined,
        risk_assessment: type === "decision" ? form.risk_assessment : undefined,
        importance: form.importance,
        tags: [],
      });
      setForm({
        title: "", description: "", category: "",
        event_date: new Date().toISOString().split("T")[0],
        motivation: "", outcome: "", lessons_learned: "",
        prediction: "", risk_assessment: "",
        importance: 3,
      });
      setOpen(false);
      onCreated();
    } catch (e) {
      alert("创建失败: " + (e as Error).message);
    } finally {
      setLoading(false);
    }
  };

  if (!open) {
    return (
      <Button onClick={() => setOpen(true)} className="w-full">
        + 记录新事件
      </Button>
    );
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>记录新事件</CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        {/* Type selector */}
        <div>
          <label className="text-sm font-medium mb-1 block">类型</label>
          <Select value={type} onValueChange={(v) => v && setType(v)}>
            <SelectTrigger>
              <SelectValue />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="life_event">生活事件</SelectItem>
              <SelectItem value="decision">决策</SelectItem>
            </SelectContent>
          </Select>
        </div>

        <div>
          <label className="text-sm font-medium mb-1 block">标题 *</label>
          <Input
            value={form.title}
            onChange={(e) => setForm({ ...form, title: e.target.value })}
            placeholder="发生了什么？"
          />
        </div>

        <div>
          <label className="text-sm font-medium mb-1 block">日期</label>
          <Input
            type="date"
            value={form.event_date}
            onChange={(e) => setForm({ ...form, event_date: e.target.value })}
          />
        </div>

        <div>
          <label className="text-sm font-medium mb-1 block">分类</label>
          <Select value={form.category} onValueChange={(v) => setForm({ ...form, category: v || "" })}>
            <SelectTrigger>
              <SelectValue placeholder="选择分类" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="education">教育</SelectItem>
              <SelectItem value="career">职业</SelectItem>
              <SelectItem value="research">研究</SelectItem>
              <SelectItem value="personal">个人</SelectItem>
              <SelectItem value="health">健康</SelectItem>
            </SelectContent>
          </Select>
        </div>

        <div>
          <label className="text-sm font-medium mb-1 block">描述</label>
          <Textarea
            value={form.description}
            onChange={(e) => setForm({ ...form, description: e.target.value })}
            placeholder="详细描述这个事件..."
            rows={3}
          />
        </div>

        <div>
          <label className="text-sm font-medium mb-1 block">动机</label>
          <Textarea
            value={form.motivation}
            onChange={(e) => setForm({ ...form, motivation: e.target.value })}
            placeholder="为什么做这件事？"
            rows={2}
          />
        </div>

        <div>
          <label className="text-sm font-medium mb-1 block">结果</label>
          <Textarea
            value={form.outcome}
            onChange={(e) => setForm({ ...form, outcome: e.target.value })}
            placeholder="结果如何？"
            rows={2}
          />
        </div>

        <div>
          <label className="text-sm font-medium mb-1 block">教训</label>
          <Textarea
            value={form.lessons_learned}
            onChange={(e) => setForm({ ...form, lessons_learned: e.target.value })}
            placeholder="学到了什么？"
            rows={2}
          />
        </div>

        {type === "decision" && (
          <>
            <div>
              <label className="text-sm font-medium mb-1 block">预测 *</label>
              <Textarea
                value={form.prediction}
                onChange={(e) => setForm({ ...form, prediction: e.target.value })}
                placeholder="你预期会发生什么？"
                rows={2}
              />
            </div>
            <div>
              <label className="text-sm font-medium mb-1 block">风险评估</label>
              <Textarea
                value={form.risk_assessment}
                onChange={(e) => setForm({ ...form, risk_assessment: e.target.value })}
                placeholder="有什么风险？"
                rows={2}
              />
            </div>
          </>
        )}

        <div>
          <label className="text-sm font-medium mb-1 block">
            重要性: {form.importance}
          </label>
          <input
            type="range"
            min={1}
            max={5}
            value={form.importance}
            onChange={(e) => setForm({ ...form, importance: Number(e.target.value) })}
            className="w-full"
          />
        </div>

        <div className="flex gap-2">
          <Button onClick={handleSubmit} disabled={loading || !form.title.trim()}>
            {loading ? "创建中..." : "创建"}
          </Button>
          <Button variant="outline" onClick={() => setOpen(false)}>
            取消
          </Button>
        </div>
      </CardContent>
    </Card>
  );
}
