"use client";

import * as React from "react";
import { useTheme } from "@/components/providers/theme-provider";
import { toast } from "sonner";
import {
  Bell,
  Copy,
  Globe,
  KeyRound,
  Laptop,
  Moon,
  Sparkles,
  Sun,
  User,
} from "lucide-react";
import { PageHeader } from "@/components/shared/page-header";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Switch } from "@/components/ui/switch";
import { Slider } from "@/components/ui/slider";
import { Separator } from "@/components/ui/separator";
import { Avatar, AvatarFallback } from "@/components/ui/avatar";
import { useAuth } from "@/lib/auth/auth-context";
import { initials } from "@/lib/profile";
import {
  Card,
  CardContent,
  CardDescription,
  CardFooter,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import {
  Tabs,
  TabsContent,
  TabsList,
  TabsTrigger,
} from "@/components/ui/tabs";
import { cn } from "@/lib/utils";

const settingsSections = [
  { value: "profile", label: "Profile", icon: User },
  { value: "api-keys", label: "API Keys", icon: KeyRound },
  { value: "notifications", label: "Notifications", icon: Bell },
  { value: "appearance", label: "Theme", icon: Sun },
  { value: "language", label: "Language", icon: Globe },
  { value: "ai", label: "AI Settings", icon: Sparkles },
];

function saveToast(section: string) {
  toast.success(`${section} settings saved`);
}

export default function SettingsPage() {
  const { theme, setTheme } = useTheme();
  const { profile, logout } = useAuth();
  const [temperature, setTemperature] = React.useState([0.7]);
  const [maxTokens, setMaxTokens] = React.useState([2048]);

  return (
    <div>
      <PageHeader title="Settings" description="Manage your account, notifications, and AI preferences." />

      <Tabs defaultValue="profile" orientation="vertical" className="flex-row gap-6">
        <TabsList className="h-fit w-52 shrink-0 flex-col items-stretch gap-1 bg-transparent p-0">
          {settingsSections.map((section) => (
            <TabsTrigger
              key={section.value}
              value={section.value}
              className="justify-start gap-2 rounded-lg px-3 py-2 data-active:bg-accent data-active:shadow-none"
            >
              <section.icon className="size-4" /> {section.label}
            </TabsTrigger>
          ))}
        </TabsList>

        <div className="min-w-0 flex-1">
          <TabsContent value="profile">
            <Card>
              <CardHeader>
                <CardTitle>Profile</CardTitle>
                <CardDescription>Your HomeOps AI account.</CardDescription>
              </CardHeader>
              <CardContent className="space-y-5">
                <div className="flex items-center gap-4">
                  <Avatar className="size-16">
                    <AvatarFallback className="bg-gradient-to-br from-violet-500 to-indigo-600 text-lg text-white">
                      {initials(profile?.name, profile?.email)}
                    </AvatarFallback>
                  </Avatar>
                  <div>
                    <p className="text-sm font-medium">{profile?.name ?? "—"}</p>
                    <p className="text-sm text-muted-foreground">{profile?.email ?? "—"}</p>
                  </div>
                </div>
                <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
                  <div className="space-y-1.5">
                    <Label>Full Name</Label>
                    <Input value={profile?.name ?? ""} disabled placeholder="Not available" />
                  </div>
                  <div className="space-y-1.5">
                    <Label>Email</Label>
                    <Input value={profile?.email ?? ""} disabled type="email" />
                  </div>
                </div>
                <p className="text-xs text-muted-foreground">
                  Profile editing isn&apos;t available yet — the API doesn&apos;t expose an update-profile
                  endpoint. Your name is only known right after registering; if you logged in on a
                  different device it may show as unavailable.
                </p>
              </CardContent>
              <CardFooter className="justify-end border-t border-border bg-muted/30">
                <Button variant="outline" onClick={logout}>Log out</Button>
              </CardFooter>
            </Card>
          </TabsContent>

          <TabsContent value="api-keys">
            <Card>
              <CardHeader>
                <CardTitle>API Keys</CardTitle>
                <CardDescription>Manage keys used to connect HomeOps AI to external services.</CardDescription>
              </CardHeader>
              <CardContent className="space-y-3">
                {[
                  { name: "Production Key", value: "sk-homeops-••••••••••••7f2a" },
                  { name: "Development Key", value: "sk-homeops-••••••••••••9c14" },
                ].map((key) => (
                  <div
                    key={key.name}
                    className="flex items-center justify-between rounded-lg border border-border px-4 py-3"
                  >
                    <div>
                      <p className="text-sm font-medium">{key.name}</p>
                      <p className="font-mono text-xs text-muted-foreground">{key.value}</p>
                    </div>
                    <Button
                      variant="ghost"
                      size="icon"
                      onClick={() => toast.success("Copied to clipboard")}
                    >
                      <Copy className="size-4" />
                    </Button>
                  </div>
                ))}
              </CardContent>
              <CardFooter className="justify-end border-t border-border bg-muted/30">
                <Button onClick={() => toast.success("New API key generated")}>Generate New Key</Button>
              </CardFooter>
            </Card>
          </TabsContent>

          <TabsContent value="notifications">
            <Card>
              <CardHeader>
                <CardTitle>Notifications</CardTitle>
                <CardDescription>Choose what you want to be notified about.</CardDescription>
              </CardHeader>
              <CardContent className="space-y-5">
                {[
                  { label: "Maintenance reminders", description: "Get notified before scheduled maintenance is due", defaultChecked: true },
                  { label: "AI insights", description: "Proactive suggestions from HomeOps AI", defaultChecked: true },
                  { label: "Warranty expiration alerts", description: "Know before a warranty runs out", defaultChecked: true },
                  { label: "Weekly digest email", description: "A summary of activity across your homes", defaultChecked: false },
                  { label: "Product updates", description: "News about new HomeOps AI features", defaultChecked: false },
                ].map((item) => (
                  <div key={item.label} className="flex items-center justify-between gap-4">
                    <div>
                      <p className="text-sm font-medium">{item.label}</p>
                      <p className="text-sm text-muted-foreground">{item.description}</p>
                    </div>
                    <Switch defaultChecked={item.defaultChecked} />
                  </div>
                ))}
              </CardContent>
              <CardFooter className="justify-end border-t border-border bg-muted/30">
                <Button onClick={() => saveToast("Notification")}>Save Preferences</Button>
              </CardFooter>
            </Card>
          </TabsContent>

          <TabsContent value="appearance">
            <Card>
              <CardHeader>
                <CardTitle>Theme</CardTitle>
                <CardDescription>Choose how HomeOps AI looks on this device.</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="grid grid-cols-1 gap-3 sm:grid-cols-3">
                  {(
                    [
                      { value: "light", label: "Light", icon: Sun },
                      { value: "dark", label: "Dark", icon: Moon },
                      { value: "system", label: "System", icon: Laptop },
                    ] as const
                  ).map((option) => (
                    <button
                      key={option.value}
                      onClick={() => setTheme(option.value)}
                      className={cn(
                        "flex flex-col items-center gap-2 rounded-xl border-2 px-4 py-6 transition-colors",
                        theme === option.value
                          ? "border-violet-500 bg-violet-500/5"
                          : "border-border hover:border-violet-500/30"
                      )}
                    >
                      <option.icon className="size-6" />
                      <span className="text-sm font-medium">{option.label}</span>
                    </button>
                  ))}
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="language">
            <Card>
              <CardHeader>
                <CardTitle>Language &amp; Region</CardTitle>
                <CardDescription>Set your preferred language and units.</CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="space-y-1.5">
                  <Label>Language</Label>
                  <Select defaultValue="en">
                    <SelectTrigger className="w-full sm:w-64">
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="en">English (US)</SelectItem>
                      <SelectItem value="es">Español</SelectItem>
                      <SelectItem value="fr">Français</SelectItem>
                      <SelectItem value="de">Deutsch</SelectItem>
                      <SelectItem value="ur">اردو</SelectItem>
                    </SelectContent>
                  </Select>
                </div>
                <div className="space-y-1.5">
                  <Label>Measurement Units</Label>
                  <Select defaultValue="imperial">
                    <SelectTrigger className="w-full sm:w-64">
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="imperial">Imperial (°F, ft)</SelectItem>
                      <SelectItem value="metric">Metric (°C, m)</SelectItem>
                    </SelectContent>
                  </Select>
                </div>
              </CardContent>
              <CardFooter className="justify-end border-t border-border bg-muted/30">
                <Button onClick={() => saveToast("Language")}>Save Changes</Button>
              </CardFooter>
            </Card>
          </TabsContent>

          <TabsContent value="ai">
            <Card>
              <CardHeader>
                <CardTitle>AI Settings</CardTitle>
                <CardDescription>Configure the model that powers your AI Assistant.</CardDescription>
              </CardHeader>
              <CardContent className="space-y-6">
                <div className="space-y-1.5">
                  <Label>LLM Provider</Label>
                  <Select defaultValue="anthropic">
                    <SelectTrigger className="w-full sm:w-72">
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="anthropic">Anthropic</SelectItem>
                      <SelectItem value="openai">OpenAI</SelectItem>
                      <SelectItem value="gemini">Google Gemini</SelectItem>
                      <SelectItem value="ollama">Ollama (Local)</SelectItem>
                    </SelectContent>
                  </Select>
                </div>

                <div className="space-y-1.5">
                  <Label>Model</Label>
                  <Select defaultValue="claude-sonnet-5">
                    <SelectTrigger className="w-full sm:w-72">
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="claude-opus-4-8">Claude Opus 4.8</SelectItem>
                      <SelectItem value="claude-sonnet-5">Claude Sonnet 5</SelectItem>
                      <SelectItem value="claude-haiku-4-5">Claude Haiku 4.5</SelectItem>
                    </SelectContent>
                  </Select>
                </div>

                <Separator />

                <div className="space-y-2">
                  <div className="flex items-center justify-between">
                    <Label>Temperature</Label>
                    <span className="text-sm text-muted-foreground">{temperature[0].toFixed(1)}</span>
                  </div>
                  <Slider
                    value={temperature}
                    onValueChange={(value) => setTemperature(Array.isArray(value) ? [...value] : [value])}
                    min={0}
                    max={1}
                    step={0.1}
                    className="max-w-md"
                  />
                  <p className="text-xs text-muted-foreground">
                    Lower values give more focused, deterministic answers. Higher values are more creative.
                  </p>
                </div>

                <div className="space-y-2">
                  <div className="flex items-center justify-between">
                    <Label>Max Tokens</Label>
                    <span className="text-sm text-muted-foreground">{maxTokens[0].toLocaleString()}</span>
                  </div>
                  <Slider
                    value={maxTokens}
                    onValueChange={(value) => setMaxTokens(Array.isArray(value) ? [...value] : [value])}
                    min={256}
                    max={8192}
                    step={256}
                    className="max-w-md"
                  />
                </div>
              </CardContent>
              <CardFooter className="justify-end border-t border-border bg-muted/30">
                <Button onClick={() => saveToast("AI")}>Save AI Settings</Button>
              </CardFooter>
            </Card>
          </TabsContent>
        </div>
      </Tabs>
    </div>
  );
}
