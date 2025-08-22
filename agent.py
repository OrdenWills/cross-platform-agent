#!/usr/bin/env python3
"""
Cross-Platform Action Agent CLI
A universal web action agent that can perform tasks across different web interfaces.
"""
import asyncio
import os
import sys
from pathlib import Path

import click
from dotenv import load_dotenv
from loguru import logger

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.core.email_agent import EmailAgent
from src.utils.logger import agent_logger


# Load environment variables
load_dotenv()


@click.group()
@click.option('--debug', is_flag=True, help='Enable debug logging')
@click.option('--headless/--no-headless', default=True, help='Run browser in headless mode')
@click.pass_context
def cli(ctx, debug, headless):
    """Cross-Platform Action Agent - Automate tasks across web interfaces."""
    ctx.ensure_object(dict)
    ctx.obj['debug'] = debug
    ctx.obj['headless'] = headless
    
    if debug:
        logger.add(sys.stderr, level="DEBUG")


@cli.command()
@click.argument('instruction', required=True)
@click.option('--provider', '-p', 
              type=click.Choice(['gmail', 'outlook'], case_sensitive=False),
              required=True,
              help='Email provider to use')
@click.option('--gemini-key', '-k',
              envvar='GEMINI_API_KEY',
              help='Gemini API key (or set GEMINI_API_KEY env var)')
@click.option('--dry-run', is_flag=True,
              help='Parse instruction and show steps without executing')
@click.option('--cookie-file',
              help='Path to cookie file. Defaults to [provider].cookies.json')
@click.pass_context
def send_email(ctx, instruction, provider, gemini_key, dry_run, cookie_file):
    """Send an email using natural language instructions.
    
    Examples:
        agent.py send-email "Send email to john@example.com about the meeting tomorrow" -p gmail
        agent.py send-email "Email Alice saying the project is complete" -p outlook --cookie-file outlook.live.com.cookies.json
    """
    # Handle default cookie file names
    if not cookie_file:
        if provider.lower() == 'gmail':
            cookie_file = 'mail.google.com.cookies.json'
        else:
            cookie_file = 'outlook.live.com.cookies.json'
            
    if not os.path.exists(cookie_file):
        click.echo(f"❌ Error: Cookie file not found: {cookie_file}")
        sys.exit(1)
    
    if not gemini_key:
        click.echo("❌ Error: GEMINI_API_KEY is required. Set it as environment variable or use --gemini-key")
        sys.exit(1)
    
    async def run_email_task():
        try:
            click.echo(f"🚀 Starting email automation...")
            click.echo(f"   Instruction: {instruction}")
            click.echo(f"   Provider: {provider}")
            click.echo(f"   Mode: {'Dry run' if dry_run else 'Live execution'}")
            click.echo()
            
            # Initialize agent
            agent = EmailAgent(
                gemini_api_key=gemini_key,
                headless=ctx.obj['headless'],
                cookie_file=cookie_file
            )
            
            if dry_run:
                # Parse instruction only
                from src.core.base import ActionType
                parsed_data = await agent.interpreter.parse_instruction(instruction, ActionType.SEND_EMAIL)
                
                click.echo("📧 Parsed Email Data:")
                click.echo(f"   Recipient: {parsed_data.get('recipient', 'N/A')}")
                click.echo(f"   Subject: {parsed_data.get('subject', 'N/A')}")
                click.echo(f"   Body: {parsed_data.get('body', 'N/A')}")
                
                # Generate steps
                provider_obj = agent.providers[provider.lower()]
                steps = await provider_obj.generate_action_steps(parsed_data)
                
                click.echo(f"\n📋 Generated {len(steps)} Steps:")
                for i, step in enumerate(steps, 1):
                    click.echo(f"   {i}. {step.description}")
                
                return
            
            # Execute the email automation
            result = await agent.execute_action(instruction, provider.lower())
            
            if result.success:
                click.echo("✅ Email automation completed successfully!")
                click.echo(f"   {result.message}")
                
                if result.screenshot_path:
                    click.echo(f"   Screenshot: {result.screenshot_path}")
            else:
                click.echo("❌ Email automation failed!")
                click.echo(f"   Error: {result.message}")
                
                if result.error_details:
                    click.echo(f"   Details: {result.error_details}")
                
                if result.screenshot_path:
                    click.echo(f"   Error Screenshot: {result.screenshot_path}")
                
                sys.exit(1)
            
            # Show execution summary
            summary = agent.get_execution_summary()
            if summary.get("status") != "no_executions":
                click.echo(f"\n📊 Execution Summary:")
                click.echo(f"   Total Steps: {summary['total_steps']}")
                click.echo(f"   Successful: {summary['successful_steps']}")
                click.echo(f"   Failed: {summary['failed_steps']}")
                click.echo(f"   Success Rate: {summary['success_rate']:.1%}")
                
        except Exception as e:
            click.echo(f"❌ Unexpected error: {str(e)}")
            if ctx.obj['debug']:
                import traceback
                traceback.print_exc()
            sys.exit(1)
    
    # Run the async task
    asyncio.run(run_email_task())


@cli.command()
@click.option('--provider', '-p',
              type=click.Choice(['gmail', 'outlook', 'all'], case_sensitive=False),
              default='all',
              help='Test specific provider or all')
@click.option('--gemini-key', '-k',
              envvar='GEMINI_API_KEY',
              help='Gemini API key (or set GEMINI_API_KEY env var)')
@click.pass_context
def test_connectivity(ctx, provider, gemini_key):
    """Test connectivity to email providers."""
    
    async def run_connectivity_test():
        try:
            if not gemini_key:
                click.echo("⚠️  Warning: No Gemini API key provided. Some tests may be limited.")
                
            agent = EmailAgent(
                gemini_api_key=gemini_key,
                headless=ctx.obj['headless']
            )
            
            providers_to_test = (
                agent.get_supported_providers() 
                if provider == 'all' 
                else [provider.lower()]
            )
            
            click.echo(f"🔍 Testing connectivity to: {', '.join(providers_to_test)}")
            click.echo()
            
            for provider_name in providers_to_test:
                click.echo(f"Testing {provider_name}...")
                
                result = await agent.test_provider_connectivity(provider_name)
                
                if result['success']:
                    click.echo(f"   ✅ {result['message']}")
                    if result.get('screenshot_path'):
                        click.echo(f"   📸 Screenshot: {result['screenshot_path']}")
                else:
                    click.echo(f"   ❌ {result['message']}")
                
                click.echo()
                
        except Exception as e:
            click.echo(f"❌ Test failed: {str(e)}")
            if ctx.obj['debug']:
                import traceback
                traceback.print_exc()
            sys.exit(1)
    
    asyncio.run(run_connectivity_test())


@cli.command()
def providers():
    """List supported providers."""
    click.echo("📧 Supported Email Providers:")
    
    providers_info = {
        'gmail': {
            'name': 'Gmail Web',
            'url': 'https://mail.google.com',
            'notes': 'Requires Google account authentication'
        },
        'outlook': {
            'name': 'Outlook Web',
            'url': 'https://outlook.live.com',
            'notes': 'Requires Microsoft account authentication'
        }
    }
    
    for provider_id, info in providers_info.items():
        click.echo(f"  • {provider_id}")
        click.echo(f"    Name: {info['name']}")
        click.echo(f"    URL: {info['url']}")
        click.echo(f"    Notes: {info['notes']}")
        click.echo()


@cli.command()
@click.option('--format', 'output_format', 
              type=click.Choice(['text', 'json'], case_sensitive=False),
              default='text',
              help='Output format')
def logs(output_format):
    """View recent agent logs."""
    
    logs_dir = Path("logs")
    
    if not logs_dir.exists():
        click.echo("📝 No logs directory found.")
        return
    
    # Find most recent log file
    log_files = list(logs_dir.glob("agent_*.log"))
    
    if not log_files:
        click.echo("📝 No agent log files found.")
        return
    
    latest_log = max(log_files, key=lambda f: f.stat().st_mtime)
    
    if output_format == 'text':
        click.echo(f"📝 Latest log file: {latest_log}")
        click.echo("─" * 60)
        
        try:
            with open(latest_log, 'r') as f:
                lines = f.readlines()
                # Show last 20 lines
                for line in lines[-20:]:
                    click.echo(line.rstrip())
        except Exception as e:
            click.echo(f"❌ Error reading log file: {e}")
    
    elif output_format == 'json':
        # Try to find structured log file
        json_files = list(logs_dir.glob("execution_*.jsonl"))
        if json_files:
            latest_json = max(json_files, key=lambda f: f.stat().st_mtime)
            try:
                with open(latest_json, 'r') as f:
                    lines = f.readlines()
                    for line in lines[-10:]:  # Last 10 structured entries
                        click.echo(line.rstrip())
            except Exception as e:
                click.echo(f"❌ Error reading JSON log file: {e}")
        else:
            click.echo("📝 No structured log files found.")


@cli.command()
def examples():
    """Show example commands."""
    
    examples = [
        {
            "command": 'agent.py send-email "Send email to john@example.com about the meeting tomorrow" -p gmail',
            "description": "Send a meeting reminder via Gmail"
        },
        {
            "command": 'agent.py send-email "Email Alice saying the project is complete with subject Project Done" -p outlook',
            "description": "Send project update via Outlook with specific subject"
        },
        {
            "command": 'agent.py send-email "Send email to team@company.com saying Thanks for the hard work" -p gmail --dry-run',
            "description": "Parse instruction and show steps without executing"
        },
        {
            "command": 'agent.py test-connectivity -p gmail',
            "description": "Test connection to Gmail"
        },
        {
            "command": 'agent.py test-connectivity --provider all',
            "description": "Test connection to all providers"
        }
    ]
    
    click.echo("💡 Example Commands:")
    click.echo()
    
    for i, example in enumerate(examples, 1):
        click.echo(f"{i}. {example['description']}")
        click.echo(f"   {example['command']}")
        click.echo()


if __name__ == '__main__':
    cli()
