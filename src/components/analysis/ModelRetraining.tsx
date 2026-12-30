import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { percent, useModelInfo } from "@/hooks/use-model-info";
import { ModelInfo, ORIGINAL_MODEL } from "@/lib/api/misinformation";

const rows: [string, (m: ModelInfo) => string][] = [
  ["Right overall", (m) => percent(m.accuracy)],
  ["Fake articles it found", (m) => percent(m.fake_found)],
  ["Real articles it accepted", (m) => percent(m.real_found)],
  ["Right when it says fake", (m) => percent(m.right_when_it_says_fake)],
  ["Right when it says real", (m) => percent(m.right_when_it_says_real)],
  ["Test articles", (m) => m.test_articles.toLocaleString("en")],
];

export const ModelRetraining = () => {
  const { data: model, isError } = useModelInfo();
  const models = model && model.name !== ORIGINAL_MODEL.name ? [model, ORIGINAL_MODEL] : [ORIGINAL_MODEL];

  return (
    <Card className="border-border/50">
      <CardHeader>
        <CardTitle className="text-lg">Measured results</CardTitle>
        <CardDescription>
          {isError
            ? "The prediction service did not answer, so only the first model is shown."
            : "The first column is the model that answers here."}
        </CardDescription>
      </CardHeader>
      <CardContent className="space-y-4">
        <table className="w-full text-sm">
          <thead>
            <tr className="border-b align-bottom">
              <th />
              {models.map((m) => (
                <th key={m.name} className="py-2 pl-3 text-right font-medium">
                  {m === ORIGINAL_MODEL ? "First model" : "Current model"}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {rows.map(([label, value]) => (
              <tr key={label} className="border-b border-border/50">
                <th className="py-2 text-left font-normal">{label}</th>
                {models.map((m) => (
                  <td key={m.name} className="py-2 pl-3 text-right font-mono">{value(m)}</td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
        <p className="text-sm text-muted-foreground">
          The first model's test set shared 3,039 articles with its training set. On the articles it had not
          seen it was right 63.2% of the time. The current model was tested only on articles it had not seen.
        </p>
        <p className="text-sm text-muted-foreground">
          To train again, follow the steps in the README of the GitHub repository.
        </p>
      </CardContent>
    </Card>
  );
};
