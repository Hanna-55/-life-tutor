"use client";

import { useState } from "react";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { EventForm } from "@/components/EventForm";
import { Timeline } from "@/components/Timeline";
import { ChatInterface } from "@/components/ChatInterface";
import { DecisionLog } from "@/components/DecisionLog";
import { InsightPanel } from "@/components/InsightPanel";

export default function Home() {
  const [refreshKey, setRefreshKey] = useState(0);

  const handleRefresh = () => setRefreshKey((k) => k + 1);

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white border-b sticky top-0 z-10">
        <div className="max-w-6xl mx-auto px-4 py-4 flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold tracking-tight">Life Tutor</h1>
            <p className="text-sm text-gray-500">你的个人 AI 生活导师</p>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-6xl mx-auto px-4 py-6">
        <Tabs defaultValue="timeline" className="space-y-6">
          <TabsList className="w-full justify-start">
            <TabsTrigger value="timeline">时间线</TabsTrigger>
            <TabsTrigger value="chat">对话</TabsTrigger>
            <TabsTrigger value="decisions">决策</TabsTrigger>
            <TabsTrigger value="insights">洞察</TabsTrigger>
          </TabsList>

          <TabsContent value="timeline" className="space-y-4">
            <EventForm onCreated={handleRefresh} />
            <Timeline refreshKey={refreshKey} />
          </TabsContent>

          <TabsContent value="chat">
            <ChatInterface />
          </TabsContent>

          <TabsContent value="decisions">
            <DecisionLog refreshKey={refreshKey} />
          </TabsContent>

          <TabsContent value="insights">
            <InsightPanel />
          </TabsContent>
        </Tabs>
      </main>
    </div>
  );
}
