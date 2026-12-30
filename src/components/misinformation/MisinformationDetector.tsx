import { useState } from "react";
import {
  MAX_TEXT_LENGTH,
  MisinformationAPIError,
  PredictionResult,
  misinformationAPI,
  textProblem,
} from "@/lib/api/misinformation";
import { percent, useModelInfo } from "@/hooks/use-model-info";
import { MLModelCard } from "@/components/analysis/MLModelCard";
import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { Info, Loader2 } from "lucide-react";

// Made up for this page. They are not real news.
const EXAMPLES = [
  "The finance ministry said on Tuesday that the budget deficit narrowed in the third quarter, according to figures released by the statistics office. Officials declined to comment on whether spending would rise next year.",
  "You won't believe what this politician just did! Watch the shocking video before they delete it. The mainstream media is lying to you, so share this with everyone you know.",
];

export function MisinformationDetector() {
  const [text, setText] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [result, setResult] = useState<PredictionResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const { data: model } = useModelInfo();

  const change = (value: string) => {
    setText(value);
    setResult(null);
    setError(null);
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    const problem = textProblem(text);
    setResult(null);
    setError(problem);
    if (problem) return;

    setIsLoading(true);
    try {
      setResult(await misinformationAPI.predict(text));
    } catch (err) {
      setError(err instanceof MisinformationAPIError ? err.message : "Something went wrong. Please try again.");
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <Alert>
        <Info className="h-4 w-4" />
        <AlertDescription>
          This tool judges writing style, not truth. It cannot tell you whether a story really happened.
          {model && (
            <>
              {" "}In testing it was right for {percent(model.accuracy)} of articles
              {model.accuracy_first_25_words && (
                <>, and {percent(model.accuracy_first_25_words)} when shown only their first 25 words</>
              )}
              . Expect worse results on sources it was not trained on.
            </>
          )}
        </AlertDescription>
      </Alert>

      <Card>
        <CardHeader>
          <CardTitle className="text-xl">
            <label htmlFor="news-text">Paste an English news article</label>
          </CardTitle>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleSubmit} className="space-y-4" noValidate>
            <Textarea
              id="news-text"
              value={text}
              onChange={(e) => change(e.target.value)}
              placeholder="Several paragraphs work better than a headline."
              className="min-h-[200px] resize-y text-base"
              aria-describedby="news-text-count"
              disabled={isLoading}
            />
            <div className="flex justify-between items-center text-sm text-muted-foreground">
              <span id="news-text-count" className={text.length > MAX_TEXT_LENGTH ? "text-destructive" : ""}>
                {text.length.toLocaleString("en")} / {MAX_TEXT_LENGTH.toLocaleString("en")} characters
              </span>
              {text.length > 0 && (
                <Button type="button" variant="ghost" size="sm" onClick={() => change("")} disabled={isLoading}>
                  Clear
                </Button>
              )}
            </div>
            <div className="flex gap-2 flex-wrap">
              <Button type="submit" disabled={isLoading} className="w-full sm:w-auto">
                {isLoading && <Loader2 className="mr-2 h-4 w-4 animate-spin" />}
                {isLoading ? "Checking" : "Check the style"}
              </Button>
              {EXAMPLES.map((example, i) => (
                <Button key={example} type="button" variant="outline" onClick={() => change(example)} disabled={isLoading}>
                  Made-up example {i + 1}
                </Button>
              ))}
            </div>
          </form>
        </CardContent>
      </Card>

      <div aria-live="polite">
        {error && (
          <Alert variant="destructive">
            <AlertDescription>{error}</AlertDescription>
          </Alert>
        )}
        {result && <MLModelCard result={result} />}
      </div>
    </div>
  );
}
