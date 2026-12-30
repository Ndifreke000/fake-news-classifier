import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Progress } from "@/components/ui/progress";
import { Brain, CheckCircle2, AlertTriangle } from "lucide-react";
import { PredictionResult, WordPush } from "@/lib/api/misinformation";
import { percent, useModelInfo } from "@/hooks/use-model-info";

const Words = ({ title, words, className }: { title: string; words: WordPush[]; className: string }) => (
  <div className="p-3 rounded-lg bg-background/50">
    <p className="text-sm font-medium mb-2">{title}</p>
    {words.length === 0 ? (
      <p className="text-sm text-muted-foreground">None</p>
    ) : (
      <ul className="flex flex-wrap gap-2">
        {words.map(({ word, weight }) => (
          <li key={word} className={`max-w-full break-all rounded px-2 py-1 text-sm ${className}`}>
            {word} <span className="font-mono text-xs opacity-80">{weight.toFixed(2)}</span>
          </li>
        ))}
      </ul>
    )}
  </div>
);

export const MLModelCard = ({ result }: { result: PredictionResult }) => {
  const { data: model } = useModelInfo();
  const isFake = result.prediction === "fake";

  return (
    <Card className="border-border/50" data-testid="result">
      <CardHeader className="pb-2">
        <CardTitle className="flex items-center gap-2 text-lg">
          <Brain className="w-5 h-5 text-primary" />
          Style check
        </CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className="flex items-center gap-3">
          {isFake ? (
            <AlertTriangle className="w-8 h-8 shrink-0 text-destructive" />
          ) : (
            <CheckCircle2 className="w-8 h-8 shrink-0 text-success" />
          )}
          <p className="text-xl font-bold flex-1">
            {isFake ? "Written like the fake articles" : "Written like the real articles"}
          </p>
          <Badge variant={isFake ? "destructive" : "default"}>{result.prediction.toUpperCase()}</Badge>
        </div>

        <div className="space-y-2">
          <div className="flex justify-between text-sm">
            <span>Probability given by the model</span>
            <span className="font-mono font-semibold">{percent(result.confidence)}</span>
          </div>
          <Progress
            value={result.confidence * 100}
            aria-label="Probability"
            className={`h-3 ${isFake ? "[&>div]:bg-destructive" : "[&>div]:bg-success"}`}
          />
        </div>

        {result.toward_fake && result.toward_real && (
          <div>
            <div className="grid gap-3 sm:grid-cols-2">
              <Words title="Pushed toward fake" words={result.toward_fake} className="bg-destructive/10" />
              <Words title="Pushed toward real" words={result.toward_real} className="bg-success/10" />
            </div>
            <p className="text-xs text-muted-foreground mt-2">
              A larger number is a stronger push. These are the strongest words, not all of them.
            </p>
          </div>
        )}

        {result.known_words !== undefined && result.known_words < 25 && (
          <p className="text-sm text-muted-foreground">
            This text has only {result.known_words} different words that the model knows. Short texts are judged less well.
          </p>
        )}

        <p className="text-sm text-muted-foreground pt-3 border-t border-border/50">
          The model compares writing style with its training articles. It does not check whether the text is true.
          {model && (
            <> It was right for {percent(model.accuracy)} of {model.test_articles.toLocaleString("en")} test articles.</>
          )}
        </p>
      </CardContent>
    </Card>
  );
};
