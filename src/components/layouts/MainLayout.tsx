/**
 * 主布局组件 - 用于所有页面的统一布局
 */

import { ReactNode } from 'react';
import { Link, useLocation } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import { Sheet, SheetContent, SheetTrigger } from '@/components/ui/sheet';
import { Menu, Dna, FlaskConical, Microscope, Home } from 'lucide-react';

interface MainLayoutProps {
  children: ReactNode;
}

const navigation = [
  { name: '首页', path: '/', icon: Home },
  { name: 'Ly-Ly Switch Verifier', path: '/ly-ly-switch', icon: Dna },
  { name: 'Phagehicle Fusion Designer', path: '/phagehicle-fusion', icon: FlaskConical },
  { name: 'CyanopChangeable Predictor', path: '/cyanop-changeable', icon: Microscope },
];

export default function MainLayout({ children }: MainLayoutProps) {
  const location = useLocation();

  const NavLinks = () => (
    <>
      {navigation.map((item) => {
        const Icon = item.icon;
        const isActive = location.pathname === item.path;
        return (
          <Link
            key={item.path}
            to={item.path}
            className={`flex items-center gap-3 px-4 py-3 rounded-lg transition-colors ${
              isActive
                ? 'bg-primary text-primary-foreground'
                : 'text-foreground hover:bg-accent'
            }`}
          >
            <Icon className="h-5 w-5" />
            <span className="font-medium">{item.name}</span>
          </Link>
        );
      })}
    </>
  );

  return (
    <div className="flex min-h-screen w-full bg-background">
      {/* 桌面侧边栏 */}
      <aside className="hidden lg:block w-72 border-r border-border bg-card shrink-0">
        <div className="flex flex-col h-full">
          <div className="p-6 border-b border-border">
            <h1 className="text-2xl font-bold text-primary">ECyphABC</h1>
            <p className="text-sm text-muted-foreground mt-1">藻华控制蓝藻噬菌体编辑平台</p>
          </div>
          <nav className="flex-1 p-4 space-y-2">
            <NavLinks />
          </nav>
          <div className="p-4 border-t border-border">
            <p className="text-xs text-muted-foreground text-center">
              © 2026 ECyphABC
            </p>
          </div>
        </div>
      </aside>

      {/* 主内容区 */}
      <div className="flex-1 flex flex-col">
        {/* 移动端顶部导航 */}
        <header className="lg:hidden border-b border-border bg-card p-4">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-xl font-bold text-primary">ECyphABC</h1>
              <p className="text-xs text-muted-foreground">藻华控制蓝藻噬菌体编辑平台</p>
            </div>
            <Sheet>
              <SheetTrigger asChild>
                <Button variant="outline" size="icon">
                  <Menu className="h-5 w-5" />
                </Button>
              </SheetTrigger>
              <SheetContent side="left" className="w-72">
                <div className="py-4">
                  <h2 className="text-lg font-bold text-primary mb-4">导航菜单</h2>
                  <nav className="space-y-2">
                    <NavLinks />
                  </nav>
                </div>
              </SheetContent>
            </Sheet>
          </div>
        </header>

        {/* 页面内容 */}
        <main className="flex-1 overflow-auto">
          {children}
        </main>
      </div>
    </div>
  );
}
