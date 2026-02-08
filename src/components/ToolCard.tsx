/**
 * 工具卡片组件 - 用于展示各个功能模块
 */

import { ReactNode } from 'react';
import { Link } from 'react-router-dom';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { ArrowRight } from 'lucide-react';

interface ToolCardProps {
  title: string;
  description: string;
  icon: ReactNode;
  technologies: string[];
  outputs: string[];
  link: string;
}

export default function ToolCard({
  title,
  description,
  icon,
  technologies,
  outputs,
  link,
}: ToolCardProps) {
  return (
    <Card className="hover:shadow-lg transition-shadow duration-300 border-2 hover:border-primary">
      <CardHeader>
        <div className="flex items-start justify-between">
          <div className="flex items-center gap-3">
            <div className="p-3 bg-primary/10 rounded-lg text-primary">
              {icon}
            </div>
            <div>
              <CardTitle className="text-xl">{title}</CardTitle>
              <CardDescription className="mt-1">{description}</CardDescription>
            </div>
          </div>
        </div>
      </CardHeader>
      <CardContent className="space-y-4">
        <div>
          <h4 className="text-sm font-semibold text-foreground mb-2">使用技术</h4>
          <div className="flex flex-wrap gap-2">
            {technologies.map((tech, index) => (
              <Badge key={index} variant="secondary">
                {tech}
              </Badge>
            ))}
          </div>
        </div>
        <div>
          <h4 className="text-sm font-semibold text-foreground mb-2">输出结果</h4>
          <ul className="space-y-1">
            {outputs.map((output, index) => (
              <li key={index} className="text-sm text-muted-foreground flex items-start gap-2">
                <span className="text-secondary mt-0.5">•</span>
                <span>{output}</span>
              </li>
            ))}
          </ul>
        </div>
        <Link to={link}>
          <Button className="w-full group">
            开始使用
            <ArrowRight className="ml-2 h-4 w-4 group-hover:translate-x-1 transition-transform" />
          </Button>
        </Link>
      </CardContent>
    </Card>
  );
}
