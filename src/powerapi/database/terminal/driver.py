# Copyright (c) 2025, Inria
# Copyright (c) 2025, University of Lille
# All rights reserved.
#
# Redistribution and use in source and binary forms, with or without
# modification, are permitted provided that the following conditions are met:
#
# * Redistributions of source code must retain the above copyright notice, this
#   list of conditions and the following disclaimer.
#
# * Redistributions in binary form must reproduce the above copyright notice,
#   this list of conditions and the following disclaimer in the documentation
#   and/or other materials provided with the distribution.
#
# * Neither the name of the copyright holder nor the names of its
#   contributors may be used to endorse or promote products derived from
#   this software without specific prior written permission.
#
# THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS"
# AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE
# IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE
# DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE LIABLE
# FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL
# DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR
# SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER
# CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY,
# OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE
# OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
from abc import ABC
from typing import Iterable

from powerapi.database.terminal.codecs import ReportDecoders
from powerapi.database.exceptions import WriteFailed, ConnectionFailed
from powerapi.database.driver import WritableDatabase
from powerapi.report import power_report, Report


class TerminalOutput(WritableDatabase, ABC):
    """
    Terminal output database driver.
    Allow to show reports in terminal.
    """
    def __init__(self, max_size: str) -> None:
        super().__init__()
        self.data_power = None
        self.data_time = None
        self.max_size = max_size

    def connect(self) -> None:
        """
        Connect the terminal output database driver.
        :raise: ConnectionFailed if the operation fails
        """
        try:
            self.data_power = {}
            self.data_time = {}

        except OSError as exn:
            raise ConnectionFailed(f'Failed to connect the terminal output: {exn}') from exn

    @staticmethod
    def supported_write_types() -> Iterable[type[Report]]:
        """
        Return the report types that can be printed in the terminal.
        :return: Iterable of report types
        """
        return ReportDecoders.supported_types()


    def write(self, reports: Iterable[power_report]) -> None:
        """
        Save the reports for future print.
        :param reports: Iterable of reports
        :raise: WriteFailed if the operation fails
        """
        try:
            for report in reports:
                if not report.target in self.data_power and not report.metadata.get('ratio') == 1.0:
                    self.data_power[report.target] = []
                    self.data_time[report.target] = []
                if not report.metadata.get('ratio') == 1.0:
                    self.data_power[report.target].append(report.power)
                    self.data_time[report.target].append(report.timestamp)

        except OSError as exn:
            raise WriteFailed(f'Failed to save reports: {exn}') from exn

    def disconnect(self) -> None:
        """
        Disconnect the terminal output database driver and print out the result in the terminal
        """
        try:
            print('\nPower estimation ranking per target')
            print('------------------------------------------------------------------')
            print('Ranking    Target               Avg Power (W)        Time Span (s)')
            print('------------------------------------------------------------------')

            for target in self.data_power:
                self.data_power[target] = sum(self.data_power[target]) / len(self.data_power[target])
                self.data_time[target] = (max(self.data_time[target]) - min(self.data_time[target])).total_seconds()

            data_order = dict(sorted(self.data_power.items(), key=lambda item: item[1], reverse=True))

            rank = 1
            for target in data_order:
                if self.max_size != 0 and rank > self.max_size:
                    break
                line = '{:<10} {:<20} {:<20} {:<20}' .format(rank, target, data_order[target], self.data_time[target])
                print(line)
                rank += 1

        except OSError as exn:
            raise WriteFailed(f'Failed to write reports to the console: {exn}') from exn
