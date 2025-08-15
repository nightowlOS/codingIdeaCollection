import { Badge } from "@/components/ui/badge";

interface KeywordsProps {
  keywords: string[];
}

export function Keywords({ keywords }: KeywordsProps) {
  return (
    <div className="flex flex-wrap gap-2">
      {keywords.map((keyword, index) => (
        <Badge key={index} variant="secondary">
          {keyword}
        </Badge>
      ))}
    </div>
  );
}
