"use client";

import { useEffect, useRef, useState } from "react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { api } from "@/lib/api";
import type { Conversation, ConversationListItem } from "@/lib/types";

export function ChatInterface() {
  const [conversations, setConversations] = useState<ConversationListItem[]>([]);
  const [currentId, setCurrentId] = useState<string | null>(null);
  const [messages, setMessages] = useState<{ role: "user" | "assistant"; content: string; sources?: string[] }[]>([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [showHistory, setShowHistory] = useState(false);
  const scrollRef = useRef<HTMLDivElement>(null);

  useEffect(() => { scrollRef.current?.scrollTo(0, scrollRef.current.scrollHeight); }, [messages]);
  useEffect(() => { loadConversations(); }, []);

  const loadConversations = async () => {
    try {
      const list = await api.listConversations();
      setConversations(list);
    } catch { /* noop */ }
  };

  const startNewChat = async () => {
    try {
      const conv = await api.createConversation();
      setCurrentId(conv.id);
      setMessages([]);
      setShowHistory(false);
    } catch { /* noop */ }
  };

  const openConversation = async (id: string) => {
    try {
      const conv = await api.getConversation(id);
      setCurrentId(conv.id);
      setMessages(conv.messages || []);
      setShowHistory(false);
    } catch { /* noop */ }
  };

  const saveCurrent = async () => {
    if (!currentId || messages.length === 0) return;
    try {
      await api.saveMessages(currentId, messages);
      loadConversations();
    } catch { /* noop */ }
  };

  const deleteConversation = async (id: string, e: React.MouseEvent) => {
    e.stopPropagation();
    try {
      await api.deleteConversation(id);
      if (currentId === id) {
        setCurrentId(null);
        setMessages([]);
      }
      loadConversations();
    } catch { /* noop */ }
  };

  const handleSend = async () => {
    if (!input.trim() || loading) return;
    const userMessage = input.trim();
    setInput("");
    const newMessages = [...messages, { role: "user" as const, content: userMessage }];
    setMessages(newMessages);
    setLoading(true);

    // Auto-create conversation if none
    let convId = currentId;
    if (!convId) {
      try {
        const conv = await api.createConversation();
        convId = conv.id;
        setCurrentId(convId);
      } catch { convId = null; }
    }

    try {
      const res = await api.chat(userMessage);
      const updated = [...newMessages, { role: "assistant" as const, content: res.reply, sources: res.sources }];
      setMessages(updated);
      // Auto-save
      if (convId) {
        try { await api.saveMessages(convId, updated); loadConversations(); } catch { /* noop */ }
      }
    } catch {
      setMessages([...newMessages, { role: "assistant", content: "服务暂时不可用，请确认后端已启动。" }]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex gap-4 h-[550px]">
      {/* Sidebar */}
      <div className="w-56 flex-shrink-0 flex flex-col gap-2">
        <Button onClick={startNewChat} className="w-full">+ 新建对话</Button>
        <Button variant="outline" onClick={() => { loadConversations(); setShowHistory(!showHistory); }} className="w-full text-sm">
          {showHistory ? "收起历史" : "历史记录"}
        </Button>

        {showHistory && (
          <div className="flex-1 overflow-y-auto space-y-1 mt-1">
            {conversations.length === 0 && (
              <p className="text-xs text-gray-400 px-1">暂无历史对话</p>
            )}
            {conversations.map((c) => (
              <div
                key={c.id}
                onClick={() => openConversation(c.id)}
                className={`p-2 rounded cursor-pointer text-sm group flex justify-between items-center ${
                  c.id === currentId ? "bg-blue-100" : "hover:bg-gray-100"
                }`}
              >
                <div className="truncate flex-1">
                  <div className="truncate font-medium text-xs">{c.title}</div>
                  <div className="text-xs text-gray-400">{c.message_count} 条消息</div>
                </div>
                <button
                  onClick={(e) => deleteConversation(c.id, e)}
                  className="opacity-0 group-hover:opacity-100 text-red-400 hover:text-red-600 ml-1 text-xs"
                >
                  ✕
                </button>
              </div>
            ))}
          </div>
        )}

        {currentId && messages.length > 0 && (
          <Button variant="ghost" size="sm" onClick={saveCurrent} className="text-xs">
            保存当前对话
          </Button>
        )}
      </div>

      {/* Chat area */}
      <Card className="flex-1 flex flex-col min-w-0">
        <CardHeader className="pb-2 flex-shrink-0">
          <CardTitle className="text-base">
            {currentId
              ? conversations.find((c) => c.id === currentId)?.title || "对话"
              : "新对话"}
          </CardTitle>
        </CardHeader>
        <CardContent className="flex-1 flex flex-col min-h-0">
          <div ref={scrollRef} className="flex-1 overflow-y-auto space-y-3 mb-3 pr-2">
            {messages.length === 0 && (
              <div className="text-gray-500 text-center py-12">
                <p className="text-lg mb-2">我是你的 AI 生活导师</p>
                <p className="text-sm">基于你的个人历史提供个性化建议。</p>
              </div>
            )}
            {messages.map((msg, i) => (
              <div key={i} className={`flex ${msg.role === "user" ? "justify-end" : "justify-start"}`}>
                <div
                  className={`max-w-[80%] rounded-lg p-3 ${
                    msg.role === "user" ? "bg-blue-600 text-white" : "bg-gray-100 text-gray-900"
                  }`}
                >
                  <p className="text-sm whitespace-pre-wrap">{msg.content}</p>
                  {msg.sources && msg.sources.length > 0 && (
                    <div className="mt-2 flex flex-wrap gap-1">
                      {msg.sources.map((s, j) => (
                        <Badge key={j} variant="outline" className="text-xs">{s}</Badge>
                      ))}
                    </div>
                  )}
                </div>
              </div>
            ))}
            {loading && <div className="text-gray-500 text-sm animate-pulse">思考中...</div>}
          </div>
          <div className="flex gap-2 flex-shrink-0">
            <Input value={input} onChange={(e) => setInput(e.target.value)} onKeyDown={(e) => e.key === "Enter" && handleSend()} placeholder="输入你的问题..." disabled={loading} />
            <Button onClick={handleSend} disabled={loading || !input.trim()}>发送</Button>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
