import { YTDLiveChatSetting } from '@/entrypoints/content/features/YTDLiveChatSetting/components/YTDLiveChatSetting';
import styles from '../styles/settings.css?inline';

export default function Settings({ onClose }: { onClose: () => void }) {
  return <>
    <style>{styles}</style>
    <YTDLiveChatSetting open onOpenChange={open => { if (!open) onClose(); }} />
  </>;
}
