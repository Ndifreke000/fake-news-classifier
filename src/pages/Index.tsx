import { AdvancedAnalyzer } from "@/components/analysis/AdvancedAnalyzer";
import { Shield, Brain, History, LogOut, Menu } from "lucide-react";
import { Card } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { useNavigate } from "react-router-dom";
import { MisinformationDetector } from "@/components/misinformation";
import { ModelRetraining } from "@/components/analysis/ModelRetraining";
import { supabase, supabaseConfigured } from "@/integrations/supabase/client";
import { useEffect, useState } from "react";
import { toast } from "sonner";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";

const Index = () => {
  const navigate = useNavigate();
  const [user, setUser] = useState<any>(null);

  useEffect(() => {
    supabase.auth.getSession().then(({ data: { session } }) => {
      setUser(session?.user ?? null);
    });

    const {
      data: { subscription },
    } = supabase.auth.onAuthStateChange((_event, session) => {
      setUser(session?.user ?? null);
    });

    return () => subscription.unsubscribe();
  }, []);

  const handleSignOut = async () => {
    await supabase.auth.signOut();
    toast.success("Signed out successfully");
  };

  return (
    <div className="min-h-screen bg-gradient-subtle">
      {/* Navigation */}
      <nav className="bg-card/80 backdrop-blur-md border-b border-border sticky top-0 z-50 shadow-sm">
        <div className="container mx-auto max-w-6xl px-4 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3 cursor-pointer" onClick={() => navigate("/")}>
              <Shield className="w-8 h-8 text-primary" />
              <div>
                <h2 className="text-xl font-bold">News Style Checker</h2>
                <p className="text-xs text-muted-foreground">Fake news model demo</p>
              </div>
            </div>
            
            <div className="flex items-center gap-4">
              {user ? (
                <>
                  <Button
                    variant="ghost"
                    onClick={() => navigate("/history")}
                    className="hidden sm:flex items-center gap-2"
                  >
                    <History className="w-4 h-4" />
                    History
                  </Button>
                  <Button
                    variant="ghost"
                    onClick={() => navigate("/insights")}
                    className="hidden sm:flex items-center gap-2"
                  >
                    <Brain className="w-4 h-4" />
                    Insights
                  </Button>
                  <DropdownMenu>
                    <DropdownMenuTrigger asChild>
                      <Button variant="ghost" size="icon" className="sm:hidden">
                        <Menu className="w-5 h-5" />
                      </Button>
                    </DropdownMenuTrigger>
                    <DropdownMenuContent align="end">
                      <DropdownMenuItem onClick={() => navigate("/history")}>
                        <History className="w-4 h-4 mr-2" />
                        History
                      </DropdownMenuItem>
                      <DropdownMenuItem onClick={() => navigate("/insights")}>
                        <Brain className="w-4 h-4 mr-2" />
                        Insights
                      </DropdownMenuItem>
                      <DropdownMenuItem onClick={handleSignOut}>
                        <LogOut className="w-4 h-4 mr-2" />
                        Sign Out
                      </DropdownMenuItem>
                    </DropdownMenuContent>
                  </DropdownMenu>
                  <Button
                    variant="outline"
                    onClick={handleSignOut}
                    className="hidden sm:flex items-center gap-2"
                  >
                    <LogOut className="w-4 h-4" />
                    Sign Out
                  </Button>
                </>
              ) : supabaseConfigured && (
                <Button onClick={() => navigate("/auth")} variant="default">
                  Sign In
                </Button>
              )}
            </div>
          </div>
        </div>
      </nav>

      {/* Hero Section */}
      <header className="bg-gradient-hero py-8 md:py-12 px-4 shadow-lg">
        <div className="max-w-4xl mx-auto text-center">
          <h1 className="text-4xl md:text-5xl font-bold text-primary-foreground mb-4">
            News Style Checker
          </h1>
          <p className="text-lg md:text-xl text-primary-foreground/90 max-w-2xl mx-auto">
            Is a news text written more like the real articles or the fake ones? See the probability and the words behind it.
          </p>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-4xl mx-auto px-4 py-8">
        {/* Analyzer */}
        <div className="space-y-8">
          <MisinformationDetector />
          {supabaseConfigured && <AdvancedAnalyzer />}
          <ModelRetraining />
        </div>
      </main>

      {/* Footer */}
      <footer className="mt-16 py-8 px-4 border-t border-border">
        <div className="max-w-4xl mx-auto text-center">
          <p className="text-sm text-muted-foreground">
            A learning project. Do not use it to decide whether a story is true.
          </p>
        </div>
      </footer>
    </div>
  );
};

export default Index;
