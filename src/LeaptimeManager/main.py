# Copyright (C) 2021-2023 Himadri Sekhar Basu <hsb10@iitbbs.ac.in>
#
# This file is part of LeapTime Manager.
#
# LeapTime Manager is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# LeapTime Manager is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with LeapTime Manager. If not, see <http://www.gnu.org/licenses/>
# or write to the Free Software Foundation, Inc., 51 Franklin Street,
# Fifth Floor, Boston, MA 02110-1301, USA..
#
# Author: Himadri Sekhar Basu <hsb10@iitbbs.ac.in>
#

# import the necessary modules!
import gettext
import locale
import logging
import os
import setproctitle
import subprocess
import sys

# imports from current package
from LeaptimeManager.common import LOGFILE, __version__
from LeaptimeManager.cli_args import APP, LOCALE_DIR, command_line_args


# i18n
locale.bindtextdomain(APP, LOCALE_DIR)
gettext.bindtextdomain(APP, LOCALE_DIR)
gettext.textdomain(APP)
_ = gettext.gettext

module_logger = logging.getLogger('LeaptimeManager.main')


def restore_apt_packages(args):
	try:
		import apt_pkg
		from LeaptimeManager.appBackup_backend import AppBackup_backend
	except ImportError as error:
		print(_("APT restore failed: %s") % error, file=sys.stderr)
		return 1

	try:
		names = AppBackup_backend.read_package_list(args.input)
		if args.package:
			selected = set(args.package)
			unknown = selected.difference(names)
			if unknown:
				raise ValueError(_("Packages not in the saved list: %s") % ", ".join(sorted(unknown)))
			names = [name for name in names if name in selected]

		apt_pkg.init()
		packages = []
		unavailable = []
		for name, candidate in AppBackup_backend.restore_candidates(apt_pkg.Cache(None), names):
			if candidate is None:
				unavailable.append(name)
			else:
				packages.append("%s=%s" % (name, candidate.ver_str))

		if unavailable:
			raise ValueError(_("No downloadable candidate for: %s") % ", ".join(unavailable))
		if not packages:
			print(_("No packages need to be installed."))
			return 0
		if not (args.dry_run or args.yes or sys.stdin.isatty()):
			raise ValueError(_("Use --yes to restore packages without a terminal."))

		command = ["apt-get", "--no-remove", "install", "--"] + packages
		if args.dry_run or not args.yes:
			subprocess.run(command[:1] + ["--simulate"] + command[1:], check=True)
			if args.dry_run:
				return 0
			answer = input(_("Install these packages? [y/N] ")).strip().lower()
			if answer not in ("y", "yes"):
				print(_("APT restore cancelled."), file=sys.stderr)
				return 1

		env = dict(os.environ, DEBIAN_FRONTEND="noninteractive")
		subprocess.run(
			command[:1] + ["--assume-yes"] + command[1:],
			check=True, stdin=subprocess.DEVNULL, env=env,
		)
	except (OSError, ValueError, EOFError, apt_pkg.Error, subprocess.CalledProcessError) as error:
		print(_("APT restore failed: %s") % error, file=sys.stderr)
		return 1
	except KeyboardInterrupt:
		print(_("APT restore cancelled."), file=sys.stderr)
		return 130
	return 0


def start_LTMCli():
	parser = command_line_args()
	args = parser.parse_args()
	setproctitle.setproctitle(APP)

	if args.show_version:
		print("%s: version %s" % (APP, __version__))
		return 0

	if args.start_window and args.feature:
		parser.error(_("--gui cannot be used with a command"))

	if (args.feature, args.operation) == ("apt", "backup"):
		from LeaptimeManager.apt_schedule import export_packages

		try:
			export_packages(args.output)
		except (ImportError, OSError, EOFError, ValueError) as error:
			print(_("APT backup failed: %s") % error, file=sys.stderr)
			return 1
		return 0

	if (args.feature, args.operation) == ("apt", "schedule"):
		from LeaptimeManager.apt_schedule import AptSchedule, describe_status

		schedule = AptSchedule()
		try:
			if args.schedule_action == "set":
				schedule.configure(args.frequency, args.destination)
			elif args.schedule_action == "disable":
				schedule.disable()
			elif args.schedule_action == "run":
				path = schedule.run()
				if path is not None:
					print(path)
			else:
				print("\n".join(describe_status(schedule.status())))
		except (ImportError, OSError, EOFError, ValueError, RuntimeError) as error:
			print(_("APT backup schedule failed: %s") % error, file=sys.stderr)
			return 1
		return 0

	if (args.feature, args.operation) == ("apt", "restore"):
		return restore_apt_packages(args)

	if args.start_window:
		from LeaptimeManager.gui import run_LTMwindow

		logger = logging.getLogger('LeaptimeManager')
		logger.setLevel(logging.DEBUG)
		log_format = logging.Formatter(
			'%(asctime)s %(name)s:%(lineno)d - %(levelname)s: %(message)s'
		)
		file_handler = logging.FileHandler(LOGFILE)
		file_handler.setLevel(logging.INFO)
		file_handler.setFormatter(log_format)
		logger.addHandler(file_handler)

		if args.show_debug:
			stream_handler = logging.StreamHandler()
			stream_handler.setLevel(logging.DEBUG)
			stream_handler.setFormatter(log_format)
			logger.addHandler(stream_handler)

		module_logger.debug(_("Starting GUI from terminal..."))
		run_LTMwindow()
		return 0

	parser.print_help()
	return 0
